"""Module đặt món tại bàn & quản lý bàn ăn cho Quán Cơm Chiên (Issue #2 + US-02 + US-07)."""

from dataclasses import dataclass, field
from pathlib import Path
import sqlite3
from typing import Any, Optional, Sequence, Union

from src.database import get_connection

TABLE_AVAILABLE = "Trống"
TABLE_OCCUPIED = "Đang phục vụ"
TABLE_PAYING = "Chờ thanh toán"
VALID_TABLE_STATUSES = (TABLE_AVAILABLE, TABLE_OCCUPIED, TABLE_PAYING)
ORDER_DRAFT = "Nháp"
ORDER_PENDING = "Chờ chế biến"


@dataclass
class DiningTable:
    """Đại diện cho một bàn ăn trong quán."""

    table_number: int
    capacity: int = 4
    status: str = TABLE_AVAILABLE


@dataclass
class OrderItem:
    """Đại diện cho một món ăn đã chọn trong đơn đặt món tại bàn."""

    item_id: str
    name: str
    price: float
    quantity: int
    note: str = ""

    @property
    def subtotal(self) -> float:
        """Thành tiền của dòng món ăn."""
        return self.price * self.quantity


@dataclass
class TableOrder:
    """Đại diện cho đơn đặt món tại một bàn."""

    order_id: str
    table_number: int
    items: list[OrderItem] = field(default_factory=list)
    status: str = ORDER_DRAFT

    @property
    def total_amount(self) -> float:
        """Tổng tiền tạm tính của toàn bộ đơn hàng."""
        return sum(item.subtotal for item in self.items)


class OrderService:
    """Quản lý chọn bàn, thêm/xóa món, tính tạm tính và gửi đơn xuống bếp (Chương 4)."""

    def __init__(self, table_count: int = 10) -> None:
        if isinstance(table_count, bool) or not isinstance(table_count, int) or table_count <= 0:
            raise ValueError("Số lượng bàn phải là số nguyên lớn hơn 0.")
        self._tables: dict[int, DiningTable] = {
            num: DiningTable(table_number=num) for num in range(1, table_count + 1)
        }
        self._orders: dict[str, TableOrder] = {}
        self._next_seq: int = 1

    @staticmethod
    def _validate_text(value: str, field_name: str) -> str:
        cleaned = value.strip() if isinstance(value, str) else ""
        if not cleaned:
            raise ValueError(f"{field_name} không được để trống.")
        return cleaned

    def _require_draft_order(self, order_id: str) -> TableOrder:
        order = self.get_order(order_id)
        if order.status != ORDER_DRAFT:
            raise ValueError("Đơn hàng đã được gửi xuống bếp, không thể chỉnh sửa.")
        return order

    def list_tables(self, only_available: bool = False) -> list[DiningTable]:
        """Trả về danh sách các bàn trong quán (hỗ trợ lọc bàn trống)."""
        tables = list(self._tables.values())
        if only_available:
            return [t for t in tables if t.status == TABLE_AVAILABLE]
        return tables

    def get_table(self, table_number: int) -> DiningTable:
        """Lấy thông tin một bàn theo số bàn."""
        if isinstance(table_number, bool) or not isinstance(table_number, int) or table_number <= 0:
            raise ValueError("Số bàn phải lớn hơn 0.")
        if table_number not in self._tables:
            raise KeyError(f"Không tìm thấy bàn số {table_number}.")
        return self._tables[table_number]

    def create_order(self, table_number: int) -> TableOrder:
        """Tạo đơn đặt món mới cho một bàn đang trống và đánh dấu bàn đang phục vụ."""
        table = self.get_table(table_number)
        if table.status != TABLE_AVAILABLE:
            raise ValueError(f"Bàn số {table_number} hiện không trống.")

        order_id = f"ORD-{self._next_seq:03d}"
        self._next_seq += 1
        order = TableOrder(order_id=order_id, table_number=table_number)
        self._orders[order_id] = order
        table.status = TABLE_OCCUPIED
        return order

    def get_order(self, order_id: str) -> TableOrder:
        """Lấy thông tin đơn hàng theo mã đơn."""
        if order_id not in self._orders:
            raise KeyError(f"Không tìm thấy đơn hàng '{order_id}'.")
        return self._orders[order_id]

    def add_item(
        self,
        order_id: str,
        item_id: str,
        name: str,
        price: float,
        quantity: int,
        note: str = "",
        available: bool = True,
    ) -> OrderItem:
        """Thêm món ăn vào đơn hàng nháp và gộp số lượng nếu trùng món và ghi chú."""
        order = self._require_draft_order(order_id)
        if not available:
            raise ValueError(f"Món '{name}' hiện đã hết, không thể đặt.")

        clean_id = self._validate_text(item_id, "Mã món")
        clean_name = self._validate_text(name, "Tên món")
        if isinstance(price, bool) or not isinstance(price, (int, float)) or price <= 0:
            raise ValueError("Đơn giá món phải lớn hơn 0.")
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Số lượng món phải lớn hơn 0.")

        clean_note = note.strip() if isinstance(note, str) else ""
        for existing in order.items:
            if existing.item_id == clean_id and existing.note == clean_note:
                existing.quantity += quantity
                return existing

        item = OrderItem(
            item_id=clean_id,
            name=clean_name,
            price=float(price),
            quantity=quantity,
            note=clean_note,
        )
        order.items.append(item)
        return item

    def remove_item(self, order_id: str, item_id: str) -> OrderItem:
        """Xóa một món khỏi đơn hàng nháp theo mã món."""
        order = self._require_draft_order(order_id)
        for index, item in enumerate(order.items):
            if item.item_id == item_id:
                return order.items.pop(index)
        raise KeyError(f"Không tìm thấy món '{item_id}' trong đơn '{order_id}'.")

    def calculate_total(self, order_id: str) -> float:
        """Tính tổng tiền tạm tính hiện tại của đơn hàng."""
        order = self.get_order(order_id)
        return order.total_amount

    def submit_order(self, order_id: str) -> TableOrder:
        """Xác nhận gửi đơn hàng xuống bếp và chuyển trạng thái sang Chờ chế biến."""
        order = self._require_draft_order(order_id)
        if not order.items:
            raise ValueError("Không thể gửi đơn hàng khi chưa có món nào.")
        order.status = ORDER_PENDING
        return order


class OrderRepository:
    """Tầng truy xuất SQLite cho Đặt món (US-02) và Quản lý bàn ăn (US-07)."""

    def __init__(self, db_path: Union[str, Path]) -> None:
        self.db_path = db_path

    def list_tables(self, status: Optional[str] = None) -> list[dict[str, Any]]:
        """Lấy danh sách bàn kèm thông tin đơn OPEN hiện tại (nếu có)."""
        conn = get_connection(self.db_path)
        try:
            where = "WHERE dt.status = ?" if status else ""
            params: list[Any] = [status] if status else []
            rows = conn.execute(
                f"""
                SELECT
                    dt.id,
                    dt.table_number,
                    dt.capacity,
                    dt.status,
                    o.id AS open_order_id,
                    o.created_at AS order_created_at,
                    COALESCE(SUM(oi.quantity), 0) AS total_items,
                    COALESCE(SUM(oi.quantity * oi.unit_price), 0) AS subtotal
                FROM dining_tables dt
                LEFT JOIN orders o ON o.table_id = dt.id AND o.status = 'OPEN'
                LEFT JOIN order_items oi ON oi.order_id = o.id
                {where}
                GROUP BY dt.id, o.id
                ORDER BY dt.table_number ASC;
                """,
                params,
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

    def list_menu_items(self, only_available: bool = False) -> list[dict[str, Any]]:
        """Lấy thực đơn từ SQLite để nhân viên chọn món."""
        conn = get_connection(self.db_path)
        try:
            where = "WHERE available = 1" if only_available else ""
            rows = conn.execute(
                f"""
                SELECT item_id, name, price, category, image_url, available
                FROM menu_items
                {where}
                ORDER BY available DESC, category ASC, item_id ASC;
                """
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

    def list_open_orders_summary(self) -> list[dict[str, Any]]:
        """Lấy danh sách đơn đang mở kèm các món và trạng thái bếp để phục vụ theo dõi."""
        conn = get_connection(self.db_path)
        try:
            order_rows = conn.execute(
                """
                SELECT o.id, o.table_id, dt.table_number, o.status, o.created_at
                FROM orders o
                JOIN dining_tables dt ON dt.id = o.table_id
                WHERE o.status = 'OPEN'
                ORDER BY o.created_at DESC;
                """
            ).fetchall()

            results: list[dict[str, Any]] = []
            for order in order_rows:
                items = conn.execute(
                    """
                    SELECT oi.id, oi.menu_item_id, m.name, oi.quantity, oi.unit_price,
                           oi.note, oi.kitchen_status
                    FROM order_items oi
                    JOIN menu_items m ON m.item_id = oi.menu_item_id
                    WHERE oi.order_id = ?
                    ORDER BY oi.id ASC;
                    """,
                    (order["id"],),
                ).fetchall()
                item_list = [dict(i) for i in items]
                subtotal = sum(i["quantity"] * i["unit_price"] for i in item_list)
                results.append(
                    {
                        **dict(order),
                        "items": item_list,
                        "subtotal": subtotal,
                    }
                )
            return results
        finally:
            conn.close()

    def create_and_submit_order(
        self,
        table_id: Any,
        items: Sequence[dict[str, Any]],
        waiter_id: Optional[int] = None,
    ) -> dict[str, Any]:
        """Tạo đơn mới cho bàn trống, lưu các món ở trạng thái 'Chờ chế biến' và đổi trạng thái bàn."""
        try:
            clean_table_id = int(table_id)
        except (TypeError, ValueError) as exc:
            raise ValueError("Vui lòng chọn số bàn hợp lệ trước khi gửi đơn.") from exc

        if not items:
            raise ValueError("Đơn hàng chưa có món nào. Vui lòng chọn ít nhất 1 món.")

        conn = get_connection(self.db_path)
        try:
            table = conn.execute(
                "SELECT id, table_number, status FROM dining_tables WHERE id = ?;",
                (clean_table_id,),
            ).fetchone()
            if table is None:
                raise ValueError("Bàn ăn đã chọn không tồn tại.")
            if table["status"] != TABLE_AVAILABLE:
                raise ValueError(
                    f"Bàn {table['table_number']} đang ở trạng thái '{table['status']}', không thể tạo đơn mới."
                )

            existing_open = conn.execute(
                "SELECT id FROM orders WHERE table_id = ? AND status = 'OPEN';",
                (clean_table_id,),
            ).fetchone()
            if existing_open is not None:
                raise ValueError(f"Bàn {table['table_number']} hiện đã có đơn #{existing_open['id']} đang mở.")

            validated_rows: list[tuple[str, int, float, str]] = []
            for entry in items:
                menu_item_id = str(entry.get("menu_item_id", "")).strip()
                note = str(entry.get("note", "")).strip()
                try:
                    quantity = int(entry.get("quantity", 0))
                except (TypeError, ValueError) as exc:
                    raise ValueError("Số lượng món phải là số nguyên dương.") from exc
                if quantity <= 0:
                    raise ValueError("Số lượng mỗi món phải lớn hơn 0.")

                menu_row = conn.execute(
                    "SELECT item_id, name, price, available FROM menu_items WHERE item_id = ?;",
                    (menu_item_id,),
                ).fetchone()
                if menu_row is None:
                    raise ValueError(f"Món có mã '{menu_item_id}' không tồn tại trong thực đơn.")
                if not menu_row["available"]:
                    raise ValueError(
                        f"Món '{menu_row['name']}' hiện đang hết món, không thể đặt."
                    )
                validated_rows.append(
                    (menu_row["item_id"], quantity, float(menu_row["price"]), note)
                )

            cursor = conn.execute(
                """
                INSERT INTO orders (table_id, waiter_id, status)
                VALUES (?, ?, 'OPEN');
                """,
                (clean_table_id, waiter_id),
            )
            order_id = int(cursor.lastrowid)

            for item_id, qty, unit_price, note in validated_rows:
                conn.execute(
                    """
                    INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price, note, kitchen_status)
                    VALUES (?, ?, ?, ?, ?, 'Chờ chế biến');
                    """,
                    (order_id, item_id, qty, unit_price, note),
                )

            conn.execute(
                "UPDATE dining_tables SET status = ? WHERE id = ?;",
                (TABLE_OCCUPIED, clean_table_id),
            )
            conn.commit()
            return {
                "order_id": order_id,
                "table_number": table["table_number"],
                "item_count": sum(r[1] for r in validated_rows),
                "subtotal": sum(r[1] * r[2] for r in validated_rows),
            }
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # ----- US-07: Quản lý danh sách bàn & Chuyển bàn -----

    def add_table(self, table_number: Any, capacity: Any) -> dict[str, Any]:
        """Thêm bàn ăn mới vào bảng dining_tables."""
        try:
            num = int(table_number)
            cap = int(capacity)
        except (TypeError, ValueError) as exc:
            raise ValueError("Số bàn và sức chứa phải là số nguyên dương.") from exc
        if num <= 0 or cap <= 0:
            raise ValueError("Số bàn và số ghế phải lớn hơn 0.")

        conn = get_connection(self.db_path)
        try:
            cursor = conn.execute(
                """
                INSERT INTO dining_tables (table_number, capacity, status)
                VALUES (?, ?, ?);
                """,
                (num, cap, TABLE_AVAILABLE),
            )
            conn.commit()
            return {"id": int(cursor.lastrowid), "table_number": num, "capacity": cap, "status": TABLE_AVAILABLE}
        except sqlite3.IntegrityError as exc:
            raise ValueError(f"Bàn số {num} đã tồn tại.") from exc
        finally:
            conn.close()

    def update_table(
        self, table_id: int, table_number: Any, capacity: Any, status: Optional[str] = None
    ) -> None:
        """Cập nhật số bàn, sức chứa hoặc trạng thái bàn."""
        try:
            num = int(table_number)
            cap = int(capacity)
        except (TypeError, ValueError) as exc:
            raise ValueError("Số bàn và sức chứa phải là số nguyên dương.") from exc
        if num <= 0 or cap <= 0:
            raise ValueError("Số bàn và số ghế phải lớn hơn 0.")

        conn = get_connection(self.db_path)
        try:
            existing = conn.execute(
                "SELECT id, status FROM dining_tables WHERE id = ?;", (table_id,)
            ).fetchone()
            if existing is None:
                raise KeyError("Không tìm thấy bàn ăn cần cập nhật.")

            next_status = status if status in VALID_TABLE_STATUSES else existing["status"]
            if next_status == TABLE_AVAILABLE:
                open_order = conn.execute(
                    "SELECT id FROM orders WHERE table_id = ? AND status = 'OPEN';", (table_id,)
                ).fetchone()
                if open_order is not None:
                    raise ValueError("Không thể chuyển bàn đang có đơn mở về trạng thái Trống.")
            conn.execute(
                """
                UPDATE dining_tables
                SET table_number = ?, capacity = ?, status = ?
                WHERE id = ?;
                """,
                (num, cap, next_status, table_id),
            )
            conn.commit()
        except sqlite3.IntegrityError as exc:
            raise ValueError(f"Số bàn {num} đã được sử dụng bởi bàn khác.") from exc
        finally:
            conn.close()

    def delete_table(self, table_id: int) -> int:
        """Xóa bàn ăn (chặn nếu bàn đang có đơn OPEN hoặc đã có lịch sử hóa đơn)."""
        conn = get_connection(self.db_path)
        try:
            table = conn.execute(
                "SELECT id, table_number, status FROM dining_tables WHERE id = ?;", (table_id,)
            ).fetchone()
            if table is None:
                raise KeyError("Không tìm thấy bàn ăn cần xóa.")

            open_order = conn.execute(
                "SELECT id FROM orders WHERE table_id = ? AND status = 'OPEN';", (table_id,)
            ).fetchone()
            if open_order is not None or table["status"] != TABLE_AVAILABLE:
                raise ValueError(
                    f"Không thể xóa Bàn {table['table_number']} vì đang có đơn hàng chưa thanh toán."
                )

            conn.execute("DELETE FROM dining_tables WHERE id = ?;", (table_id,))
            conn.commit()
            return int(table["table_number"])
        except sqlite3.IntegrityError as exc:
            raise ValueError(
                "Không thể xóa bàn đã từng phát sinh đơn hàng trong lịch sử hệ thống."
            ) from exc
        finally:
            conn.close()

    def transfer_table(self, from_table_id: Any, to_table_id: Any) -> dict[str, Any]:
        """Chuyển đơn OPEN từ bàn đang phục vụ sang bàn đích đang Trống."""
        try:
            src_id = int(from_table_id)
            dst_id = int(to_table_id)
        except (TypeError, ValueError) as exc:
            raise ValueError("Vui lòng chọn đầy đủ bàn nguồn và bàn đích hợp lệ.") from exc
        if src_id == dst_id:
            raise ValueError("Bàn đích phải khác bàn hiện tại.")

        conn = get_connection(self.db_path)
        try:
            src = conn.execute(
                "SELECT id, table_number, status FROM dining_tables WHERE id = ?;", (src_id,)
            ).fetchone()
            dst = conn.execute(
                "SELECT id, table_number, status FROM dining_tables WHERE id = ?;", (dst_id,)
            ).fetchone()
            if src is None or dst is None:
                raise ValueError("Không tìm thấy bàn nguồn hoặc bàn đích.")
            if dst["status"] != TABLE_AVAILABLE:
                raise ValueError(f"Bàn {dst['table_number']} không trống, không thể chuyển sang.")

            open_order = conn.execute(
                "SELECT id FROM orders WHERE table_id = ? AND status = 'OPEN';", (src_id,)
            ).fetchone()
            if open_order is None:
                raise ValueError(f"Bàn {src['table_number']} hiện không có đơn hàng đang mở để chuyển.")

            conn.execute(
                "UPDATE orders SET table_id = ? WHERE id = ?;",
                (dst_id, open_order["id"]),
            )
            conn.execute(
                "UPDATE dining_tables SET status = ? WHERE id = ?;",
                (TABLE_AVAILABLE, src_id),
            )
            conn.execute(
                "UPDATE dining_tables SET status = ? WHERE id = ?;",
                (TABLE_OCCUPIED, dst_id),
            )
            conn.commit()
            return {
                "order_id": int(open_order["id"]),
                "from_table": int(src["table_number"]),
                "to_table": int(dst["table_number"]),
            }
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
