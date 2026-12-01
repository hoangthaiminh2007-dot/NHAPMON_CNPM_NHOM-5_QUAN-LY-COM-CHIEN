"""Unit & Integration Test Web + SQLite cho Thanh toán (US-04) & Giảm giá/Phụ thu (US-09) theo AAA."""

import gc
from pathlib import Path
import tempfile
import unittest

from app import create_app
from src.billing_service import BillingRepository
from src.database import get_connection


class TestBillingWeb(unittest.TestCase):
    """Kiểm thử thanh toán tiền mặt/chuyển khoản, giảm giá/phụ thu và trả bàn Trống."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self._tmp.name) / "test_billing.db")
        self.app = create_app({"TESTING": True, "DATABASE_PATH": self.db_path})
        self.client = self.app.test_client()
        self.repo = BillingRepository(self.db_path)

    def tearDown(self) -> None:
        gc.collect()
        self._tmp.cleanup()

    def _seed_open_order(self, table_id: int = 1, items: list[tuple[str, int, float]] | None = None) -> int:
        conn = get_connection(self.db_path)
        try:
            conn.execute(
                "UPDATE dining_tables SET status = 'Đang phục vụ' WHERE id = ?;", (table_id,)
            )
            cur = conn.execute(
                "INSERT INTO orders (table_id, status) VALUES (?, 'OPEN');", (table_id,)
            )
            order_id = int(cur.lastrowid)
            for item_id, qty, price in items or []:
                conn.execute(
                    "INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price) "
                    "VALUES (?, ?, ?, ?);",
                    (order_id, item_id, qty, price),
                )
            conn.commit()
            return order_id
        finally:
            conn.close()

    def test_checkout_cash_saves_invoice_and_frees_table(self) -> None:
        # 1. Arrange: 2 x 35,000 + 1 x 5,000 = 75,000đ
        order_id = self._seed_open_order(1, [("M01", 2, 35000), ("D01", 1, 5000)])

        # 2. Act
        response = self.client.post(
            f"/billing/checkout/{order_id}",
            data={
                "payment_method": "Tiền mặt",
                "amount_received": "100000",
                "discount_type": "none",
                "discount_value": "0",
                "surcharge": "0",
            },
            follow_redirects=True,
        )
        inv = self.repo.list_recent_invoices()[0]
        conn = get_connection(self.db_path)
        try:
            table_status = conn.execute(
                "SELECT status FROM dining_tables WHERE id = 1;"
            ).fetchone()["status"]
            order_status = conn.execute(
                "SELECT status FROM orders WHERE id = ?;", (order_id,)
            ).fetchone()["status"]
        finally:
            conn.close()

        # 3. Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(inv["total_amount"], 75000.0)
        self.assertEqual(table_status, "Trống")
        self.assertEqual(order_status, "COMPLETED")
        self.assertIn("25,000đ", response.get_data(as_text=True))

    def test_checkout_with_percent_discount_and_surcharge(self) -> None:
        # 1. Arrange: subtotal = 100,000đ, giảm 10% (-10,000), phụ thu +5,000 => 95,000đ
        order_id = self._seed_open_order(2, [("M01", 2, 50000)])

        # 2. Act
        res = self.repo.checkout_order(
            order_id=order_id,
            payment_method="Chuyển khoản",
            discount_type="percent",
            discount_value=10,
            surcharge=5000,
        )
        invoice = self.repo.get_invoice(res["invoice_id"])

        # 3. Assert
        self.assertEqual(invoice["discount"], 10000.0)
        self.assertEqual(invoice["surcharge"], 5000.0)
        self.assertEqual(invoice["total_amount"], 95000.0)
        self.assertEqual(invoice["change_amount"], 0.0)

    def test_fixed_discount_exceeding_subtotal_clamps_total_at_zero(self) -> None:
        # 1. Arrange & 2. Act
        calc = BillingRepository.calculate_final_amounts(
            subtotal=35000, discount_type="fixed", discount_value=50000, surcharge=0
        )

        # 3. Assert
        self.assertEqual(calc["total_amount"], 0.0)

    def test_invalid_discount_percent_over_100_raises_error(self) -> None:
        # 1. Arrange
        order_id = self._seed_open_order(3, [("M01", 1, 35000)])

        # 2. Act
        response = self.client.post(
            f"/billing/checkout/{order_id}",
            data={
                "payment_method": "Tiền mặt",
                "amount_received": "50000",
                "discount_type": "percent",
                "discount_value": "120",
                "surcharge": "0",
            },
            follow_redirects=True,
        )

        # 3. Assert
        self.assertIn("không được vượt quá 100%", response.get_data(as_text=True))

    def test_checkout_insufficient_cash_or_empty_order_is_blocked(self) -> None:
        # 1. Arrange
        empty_order = self._seed_open_order(4, [])
        normal_order = self._seed_open_order(5, [("M02", 1, 45000)])

        # 2. Act
        res_empty = self.client.post(
            f"/billing/checkout/{empty_order}",
            data={"payment_method": "Tiền mặt", "amount_received": "50000"},
            follow_redirects=True,
        )
        res_short = self.client.post(
            f"/billing/checkout/{normal_order}",
            data={"payment_method": "Tiền mặt", "amount_received": "20000"},
            follow_redirects=True,
        )

        # 3. Assert
        self.assertIn("trống", res_empty.get_data(as_text=True))
        self.assertIn("nhỏ hơn tổng", res_short.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
