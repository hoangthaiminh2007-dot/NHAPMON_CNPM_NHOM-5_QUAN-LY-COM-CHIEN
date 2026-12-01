"""Module xử lý thanh toán, giảm giá/phụ thu và xuất hóa đơn (Issue #4 + US-04 + US-09)."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any, List, Optional, Union

from src.database import get_connection

VALID_PAYMENT_METHODS = ("Tiền mặt", "Chuyển khoản")
VALID_DISCOUNT_TYPES = ("none", "percent", "fixed")


@dataclass
class BillItem:
    """Đại diện cho một món ăn trong hóa đơn."""

    name: str
    quantity: int
    price: int


@dataclass
class PaymentReceipt:
    """Lưu kết quả thanh toán."""

    total: int
    amount_received: int
    change: int


class BillingService:
    """Xử lý tính tiền, thanh toán và tạo hóa đơn (giữ tương thích 100% Chương 4)."""

    def calculate_total(self, items: List[BillItem]) -> int:
        """Tính tổng tiền của đơn hàng."""
        if not items:
            raise ValueError("Đơn hàng không được để trống.")

        total = 0
        for item in items:
            if item.quantity <= 0:
                raise ValueError("Số lượng món phải lớn hơn 0.")
            if item.price < 0:
                raise ValueError("Giá món ăn không được âm.")
            total += item.quantity * item.price

        return total

    def process_payment(
        self,
        items: List[BillItem],
        amount_received: int,
    ) -> PaymentReceipt:
        """Thực hiện thanh toán và tính tiền thừa."""
        total = self.calculate_total(items)

        if amount_received < 0:
            raise ValueError("Số tiền khách đưa không hợp lệ.")
        if amount_received < total:
            raise ValueError("Số tiền khách đưa không đủ.")

        change = amount_received - total
        return PaymentReceipt(
            total=total,
            amount_received=amount_received,
            change=change,
        )

    def generate_invoice(self, items: List[BillItem]) -> str:
        """Tạo nội dung hóa đơn dạng văn bản."""
        total = self.calculate_total(items)
        invoice = ["===== HOA DON QUAN COM CHIEN ====="]
        for item in items:
            subtotal = item.quantity * item.price
            invoice.append(
                f"{item.name} | {item.quantity} x {item.price:,} = {subtotal:,} VND"
            )
        invoice.append("-------------------------------")
        invoice.append(f"TONG TIEN: {total:,} VND")
        invoice.append("================================")
        return "\n".join(invoice)


class BillingRepository:
    """Tầng truy xuất SQLite cho Thanh toán (US-04) & Giảm giá/Phụ thu (US-09)."""

    def __init__(self, db_path: Union[str, Path]) -> None:
        self.db_path = db_path

    @staticmethod
    def _parse_non_negative(raw: Any, field_name: str) -> float:
        if raw is None or (isinstance(raw, str) and not raw.strip()):
            return 0.0
        try:
            value = float(raw)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{field_name} phải là số hợp lệ.") from exc
        if value < 0:
            raise ValueError(f"{field_name} không được nhỏ hơn 0.")
        return value

    @classmethod
    def calculate_final_amounts(
        cls,
        subtotal: float,
        discount_type: str = "none",
        discount_value: Any = 0,
        surcharge: Any = 0,
    ) -> dict[str, float]:
        """Tính giảm giá (% hoặc VND), phụ thu và tổng cuối cùng (>= 0)."""
        clean_type = (discount_type or "none").strip().lower()
        if clean_type not in VALID_DISCOUNT_TYPES:
            raise ValueError("Loại giảm giá không hợp lệ.")

        valid_surcharge = cls._parse_non_negative(surcharge, "Phụ thu")
        raw_discount = cls._parse_non_negative(discount_value, "Mức giảm giá")

        if clean_type == "none":
            discount_amount = 0.0
        elif clean_type == "percent":
            if raw_discount > 100:
                raise ValueError("Mức giảm giá theo phần trăm không được vượt quá 100%.")
            discount_amount = round(subtotal * raw_discount / 100.0, 2)
        else:  # fixed
            discount_amount = raw_discount

        total_amount = max(0.0, round(subtotal - discount_amount + valid_surcharge, 2))
        return {
            "subtotal": float(subtotal),
            "discount": float(discount_amount),
            "surcharge": float(valid_surcharge),
            "total_amount": float(total_amount),
        }

    def list_open_orders(self) -> list[dict[str, Any]]:
        """Lấy danh sách các bàn đang có đơn OPEN để thanh toán."""
        conn = get_connection(self.db_path)
        try:
            order_rows = conn.execute(
                """
                SELECT o.id, o.table_id, dt.table_number, dt.status AS table_status, o.created_at
                FROM orders o
                JOIN dining_tables dt ON dt.id = o.table_id
                WHERE o.status = 'OPEN'
                ORDER BY dt.table_number ASC;
                """
            ).fetchall()

            results: list[dict[str, Any]] = []
            for order in order_rows:
                items = conn.execute(
                    """
                    SELECT oi.id, m.name AS dish_name, oi.quantity, oi.unit_price,
                           oi.note, oi.kitchen_status
                    FROM order_items oi
                    JOIN menu_items m ON m.item_id = oi.menu_item_id
                    WHERE oi.order_id = ?
                    ORDER BY oi.id ASC;
                    """,
                    (order["id"],),
                ).fetchall()
                item_list = []
                for row in items:
                    d = dict(row)
                    d["line_total"] = d["quantity"] * d["unit_price"]
                    item_list.append(d)
                results.append(
                    {
                        **dict(order),
                        "items": item_list,
                        "subtotal": sum(i["line_total"] for i in item_list),
                    }
                )
            return results
        finally:
            conn.close()

    def checkout_order(
        self,
        order_id: int,
        payment_method: str,
        amount_received: Any = None,
        discount_type: str = "none",
        discount_value: Any = 0,
        surcharge: Any = 0,
        cashier_id: Optional[int] = None,
    ) -> dict[str, Any]:
        """Xác nhận thanh toán trong 1 transaction: lưu invoices, COMPLETED đơn và trả bàn Trống."""
        clean_method = payment_method.strip() if isinstance(payment_method, str) else ""
        if clean_method not in VALID_PAYMENT_METHODS:
            raise ValueError("Phương thức thanh toán phải là 'Tiền mặt' hoặc 'Chuyển khoản'.")

        conn = get_connection(self.db_path)
        try:
            order = conn.execute(
                "SELECT id, table_id, status FROM orders WHERE id = ?;", (order_id,)
            ).fetchone()
            if order is None:
                raise KeyError(f"Không tìm thấy đơn hàng #{order_id}.")
            if order["status"] != "OPEN":
                raise ValueError(f"Đơn hàng #{order_id} đã thanh toán hoặc đã hủy.")

            item_rows = conn.execute(
                "SELECT quantity, unit_price FROM order_items WHERE order_id = ?;",
                (order_id,),
            ).fetchall()
            if not item_rows:
                raise ValueError("Không thể thanh toán đơn hàng trống (chưa có món nào).")

            subtotal = sum(float(r["quantity"]) * float(r["unit_price"]) for r in item_rows)
            amounts = self.calculate_final_amounts(
                subtotal=subtotal,
                discount_type=discount_type,
                discount_value=discount_value,
                surcharge=surcharge,
            )
            total_amount = amounts["total_amount"]

            if clean_method == "Chuyển khoản" and (
                amount_received is None or (isinstance(amount_received, str) and not amount_received.strip())
            ):
                received = total_amount
            else:
                received = self._parse_non_negative(amount_received, "Số tiền khách đưa")

            if received < total_amount:
                raise ValueError(
                    f"Số tiền khách đưa ({received:,.0f}đ) nhỏ hơn tổng cần thanh toán ({total_amount:,.0f}đ)."
                )
            change_amount = round(received - total_amount, 2)

            cursor = conn.execute(
                """
                INSERT INTO invoices (
                    order_id, cashier_id, subtotal, discount, surcharge,
                    total_amount, amount_received, change_amount, payment_method
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    order_id,
                    cashier_id,
                    amounts["subtotal"],
                    amounts["discount"],
                    amounts["surcharge"],
                    total_amount,
                    received,
                    change_amount,
                    clean_method,
                ),
            )
            invoice_id = int(cursor.lastrowid)

            conn.execute("UPDATE orders SET status = 'COMPLETED' WHERE id = ?;", (order_id,))
            conn.execute(
                "UPDATE dining_tables SET status = 'Trống' WHERE id = ?;",
                (order["table_id"],),
            )
            conn.commit()
            return {
                "invoice_id": invoice_id,
                "order_id": order_id,
                "total_amount": total_amount,
                "change_amount": change_amount,
            }
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def get_invoice(self, invoice_id: int) -> dict[str, Any]:
        """Lấy đầy đủ thông tin hóa đơn và chi tiết món để in/hiển thị."""
        conn = get_connection(self.db_path)
        try:
            inv = conn.execute(
                """
                SELECT inv.*, dt.table_number, o.created_at AS order_created_at
                FROM invoices inv
                JOIN orders o ON o.id = inv.order_id
                JOIN dining_tables dt ON dt.id = o.table_id
                WHERE inv.id = ?;
                """,
                (invoice_id,),
            ).fetchone()
            if inv is None:
                raise KeyError(f"Không tìm thấy hóa đơn #{invoice_id}.")

            items = conn.execute(
                """
                SELECT m.name AS dish_name, oi.quantity, oi.unit_price, oi.note
                FROM order_items oi
                JOIN menu_items m ON m.item_id = oi.menu_item_id
                WHERE oi.order_id = ?
                ORDER BY oi.id ASC;
                """,
                (inv["order_id"],),
            ).fetchall()
            item_list = [{**dict(r), "line_total": r["quantity"] * r["unit_price"]} for r in items]
            return {**dict(inv), "items": item_list}
        finally:
            conn.close()

    def list_recent_invoices(self, limit: int = 10) -> list[dict[str, Any]]:
        """Lấy các hóa đơn đã thanh toán gần nhất."""
        conn = get_connection(self.db_path)
        try:
            rows = conn.execute(
                """
                SELECT inv.id, inv.order_id, dt.table_number, inv.subtotal,
                       inv.discount, inv.surcharge, inv.total_amount,
                       inv.payment_method, inv.paid_at
                FROM invoices inv
                JOIN orders o ON o.id = inv.order_id
                JOIN dining_tables dt ON dt.id = o.table_id
                ORDER BY inv.paid_at DESC, inv.id DESC
                LIMIT ?;
                """,
                (limit,),
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()
