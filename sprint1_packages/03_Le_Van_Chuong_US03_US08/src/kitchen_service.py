"""Kitchen Display & Chỉnh sửa đơn đang mở (Issue #3 + Sprint 1 US-03 + US-08)."""

from pathlib import Path
from typing import Any, Optional, Union

from src.database import get_connection

PENDING = "Chờ chế biến"
COOKING = "Đang chế biến"
DONE = "Hoàn thành"

# Thứ tự hợp lệ: chỉ được chuyển sang trạng thái kế tiếp
NEXT_STATUS = {
    PENDING: COOKING,
    COOKING: DONE,
}

ALL_KITCHEN_STATUSES = (PENDING, COOKING, DONE)


class KitchenService:
    """Xử lý phiếu bếp trên bộ nhớ (giữ tương thích 100% Chương 4)."""

    def __init__(self):
        # {ticket_id: {"table": int, "dish": str, "status": str}}
        self.tickets = {}
        self._next_id = 1

    def add_ticket(self, table, dish):
        """Nhận món mới từ bàn, trạng thái ban đầu là Chờ chế biến."""
        if table <= 0:
            raise ValueError("Số bàn phải lớn hơn 0")
        if not dish or not dish.strip():
            raise ValueError("Tên món không được để trống")
        ticket_id = self._next_id
        self._next_id += 1
        self.tickets[ticket_id] = {"table": table, "dish": dish, "status": PENDING}
        return ticket_id

    def update_status(self, ticket_id, new_status):
        """Cập nhật trạng thái món, chỉ cho phép chuyển sang bước kế tiếp."""
        if ticket_id not in self.tickets:
            raise KeyError("Không tìm thấy phiếu món")
        current = self.tickets[ticket_id]["status"]
        if NEXT_STATUS.get(current) != new_status:
            raise ValueError(f"Không thể chuyển từ '{current}' sang '{new_status}'")
        self.tickets[ticket_id]["status"] = new_status
        return new_status

    def get_by_status(self, status):
        """Lấy danh sách món theo trạng thái (để hiển thị trên màn hình bếp)."""
        return [t for t in self.tickets.values() if t["status"] == status]


class KitchenRepository:
    """Tầng truy xuất SQLite cho Màn hình Bếp (US-03) & Gọi thêm/Hủy món (US-08)."""

    def __init__(self, db_path: Union[str, Path]) -> None:
        self.db_path = db_path

    def list_tickets(self, status_filter: Optional[str] = None) -> list[dict[str, Any]]:
        """Lấy danh sách phiếu món của các đơn OPEN theo thứ tự FIFO (đặt trước lên trên)."""
        conn = get_connection(self.db_path)
        try:
            conditions = ["o.status = 'OPEN'"]
            params: list[Any] = []
            if status_filter and status_filter in ALL_KITCHEN_STATUSES:
                conditions.append("oi.kitchen_status = ?")
                params.append(status_filter)

            where_clause = " AND ".join(conditions)
            rows = conn.execute(
                f"""
                SELECT
                    oi.id,
                    oi.order_id,
                    dt.table_number,
                    oi.menu_item_id,
                    m.name AS dish_name,
                    oi.quantity,
                    oi.unit_price,
                    oi.note,
                    oi.kitchen_status,
                    o.created_at
                FROM order_items oi
                JOIN orders o ON o.id = oi.order_id
                JOIN dining_tables dt ON dt.id = o.table_id
                JOIN menu_items m ON m.item_id = oi.menu_item_id
                WHERE {where_clause}
                ORDER BY o.created_at ASC, oi.id ASC;
                """,
                params,
            ).fetchall()

            result: list[dict[str, Any]] = []
            for row in rows:
                item = dict(row)
                item["next_status"] = NEXT_STATUS.get(item["kitchen_status"])
                result.append(item)
            return result
        finally:
            conn.close()

    def get_status_counts(self) -> dict[str, int]:
        """Đếm số phiếu món theo từng trạng thái cho các đơn đang OPEN."""
        counts = {PENDING: 0, COOKING: 0, DONE: 0}
        conn = get_connection(self.db_path)
        try:
            rows = conn.execute(
                """
                SELECT oi.kitchen_status, COUNT(*) AS cnt
                FROM order_items oi
                JOIN orders o ON o.id = oi.order_id
                WHERE o.status = 'OPEN'
                GROUP BY oi.kitchen_status;
                """
            ).fetchall()
            for row in rows:
                if row["kitchen_status"] in counts:
                    counts[row["kitchen_status"]] = int(row["cnt"])
            return counts
        finally:
            conn.close()

    def update_ticket_status(self, order_item_id: int, new_status: str) -> dict[str, Any]:
        """Chuyển trạng thái phiếu món đúng luồng 1 chiều: Chờ -> Đang -> Hoàn thành."""
        conn = get_connection(self.db_path)
        try:
            row = conn.execute(
                """
                SELECT oi.id, oi.order_id, oi.kitchen_status, m.name AS dish_name, o.status AS order_status
                FROM order_items oi
                JOIN orders o ON o.id = oi.order_id
                JOIN menu_items m ON m.item_id = oi.menu_item_id
                WHERE oi.id = ?;
                """,
                (order_item_id,),
            ).fetchone()
            if row is None:
                raise KeyError(f"Không tìm thấy phiếu món #{order_item_id}.")
            if row["order_status"] != "OPEN":
                raise ValueError("Đơn hàng đã đóng, không thể thay đổi trạng thái bếp.")

            current = row["kitchen_status"]
            expected_next = NEXT_STATUS.get(current)
            if expected_next != new_status:
                raise ValueError(
                    f"Không thể nhảy cóc trạng thái từ '{current}' sang '{new_status}'."
                )

            conn.execute(
                "UPDATE order_items SET kitchen_status = ? WHERE id = ?;",
                (new_status, order_item_id),
            )
            conn.commit()
            return {
                "id": int(row["id"]),
                "dish_name": row["dish_name"],
                "old_status": current,
                "new_status": new_status,
            }
        finally:
            conn.close()

    # ----- US-08: Gọi thêm món / Hủy món trong đơn đang mở -----

    def list_open_orders_for_modify(self) -> list[dict[str, Any]]:
        """Lấy các đơn OPEN kèm từng món, cờ can_cancel và tổng tiền tạm tính."""
        conn = get_connection(self.db_path)
        try:
            orders = conn.execute(
                """
                SELECT o.id, o.table_id, dt.table_number, o.created_at
                FROM orders o
                JOIN dining_tables dt ON dt.id = o.table_id
                WHERE o.status = 'OPEN'
                ORDER BY dt.table_number ASC;
                """
            ).fetchall()

            result: list[dict[str, Any]] = []
            for order in orders:
                item_rows = conn.execute(
                    """
                    SELECT oi.id, oi.menu_item_id, m.name AS dish_name,
                           oi.quantity, oi.unit_price, oi.note, oi.kitchen_status
                    FROM order_items oi
                    JOIN menu_items m ON m.item_id = oi.menu_item_id
                    WHERE oi.order_id = ?
                    ORDER BY oi.id ASC;
                    """,
                    (order["id"],),
                ).fetchall()
                items = []
                for r in item_rows:
                    d = dict(r)
                    d["can_cancel"] = d["kitchen_status"] == PENDING
                    d["line_total"] = d["quantity"] * d["unit_price"]
                    items.append(d)
                result.append(
                    {
                        **dict(order),
                        "items": items,
                        "subtotal": sum(i["line_total"] for i in items),
                    }
                )
            return result
        finally:
            conn.close()

    def list_available_menu_items(self) -> list[dict[str, Any]]:
        """Lấy danh sách món còn hàng để gọi bổ sung vào đơn đang mở."""
        conn = get_connection(self.db_path)
        try:
            rows = conn.execute(
                "SELECT item_id, name, price, category FROM menu_items WHERE available = 1 ORDER BY category, item_id;"
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def add_item_to_open_order(
        self, order_id: int, menu_item_id: str, quantity: Any, note: str = ""
    ) -> dict[str, Any]:
        """Gọi thêm món vào đơn đang OPEN và đẩy ngay xuống bếp ở trạng thái Chờ chế biến."""
        try:
            qty = int(quantity)
        except (TypeError, ValueError) as exc:
            raise ValueError("Số lượng gọi thêm phải là số nguyên lớn hơn 0.") from exc
        if qty <= 0:
            raise ValueError("Số lượng gọi thêm phải lớn hơn 0.")

        clean_note = note.strip() if isinstance(note, str) else ""
        conn = get_connection(self.db_path)
        try:
            order = conn.execute(
                "SELECT id, status FROM orders WHERE id = ?;", (order_id,)
            ).fetchone()
            if order is None or order["status"] != "OPEN":
                raise ValueError(f"Đơn hàng #{order_id} không tồn tại hoặc đã đóng.")

            menu_item = conn.execute(
                "SELECT item_id, name, price, available FROM menu_items WHERE item_id = ?;",
                (menu_item_id.strip(),),
            ).fetchone()
            if menu_item is None:
                raise ValueError("Món ăn đã chọn không tồn tại.")
            if not menu_item["available"]:
                raise ValueError(f"Món '{menu_item['name']}' đang hết món, không thể gọi thêm.")

            cursor = conn.execute(
                """
                INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price, note, kitchen_status)
                VALUES (?, ?, ?, ?, ?, ?);
                """,
                (order_id, menu_item["item_id"], qty, float(menu_item["price"]), clean_note, PENDING),
            )
            conn.commit()
            return {
                "order_item_id": int(cursor.lastrowid),
                "order_id": order_id,
                "dish_name": menu_item["name"],
                "quantity": qty,
            }
        finally:
            conn.close()

    def cancel_order_item(self, order_item_id: int) -> dict[str, Any]:
        """Hủy món trong đơn đang mở — CHỈ cho phép khi kitchen_status == 'Chờ chế biến'."""
        conn = get_connection(self.db_path)
        try:
            row = conn.execute(
                """
                SELECT oi.id, oi.order_id, oi.kitchen_status, m.name AS dish_name, o.status AS order_status
                FROM order_items oi
                JOIN orders o ON o.id = oi.order_id
                JOIN menu_items m ON m.item_id = oi.menu_item_id
                WHERE oi.id = ?;
                """,
                (order_item_id,),
            ).fetchone()
            if row is None:
                raise KeyError(f"Không tìm thấy món #{order_item_id} trong đơn.")
            if row["order_status"] != "OPEN":
                raise ValueError("Đơn hàng đã thanh toán/đóng, không thể hủy món.")
            if row["kitchen_status"] != PENDING:
                raise ValueError(
                    f"Không thể hủy món '{row['dish_name']}' vì bếp đã chuyển sang trạng thái "
                    f"'{row['kitchen_status']}'."
                )

            conn.execute("DELETE FROM order_items WHERE id = ?;", (order_item_id,))
            conn.commit()

            subtotal_row = conn.execute(
                "SELECT COALESCE(SUM(quantity * unit_price), 0) AS subtotal FROM order_items WHERE order_id = ?;",
                (row["order_id"],),
            ).fetchone()
            return {
                "order_id": int(row["order_id"]),
                "dish_name": row["dish_name"],
                "new_subtotal": float(subtotal_row["subtotal"]),
            }
        finally:
            conn.close()
