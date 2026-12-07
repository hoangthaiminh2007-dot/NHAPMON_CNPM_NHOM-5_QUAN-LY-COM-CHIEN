"""Unit & Integration Test Web + SQLite cho Đặt món tại bàn (US-02) theo AAA."""

import gc
from pathlib import Path
import tempfile
import unittest

from app import create_app
from src.database import get_connection
from src.order_service import OrderRepository


class TestOrderWeb(unittest.TestCase):
    """Kiểm thử chọn bàn trống, chọn món còn hàng, chặn món hết và gửi đơn xuống bếp."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self._tmp.name) / "test_order.db")
        self.app = create_app({"TESTING": True, "DATABASE_PATH": self.db_path})
        self.client = self.app.test_client()
        self.repo = OrderRepository(self.db_path)

    def tearDown(self) -> None:
        gc.collect()
        self._tmp.cleanup()

    def test_submit_order_creates_open_order_and_marks_table_occupied(self) -> None:
        # 1. Arrange
        payload = {
            "table_id": "1",
            "qty_M01": "2",
            "note_M01": "Ít cay",
            "qty_D01": "1",
            "note_D01": "",
        }

        # 2. Act
        response = self.client.post("/orders/submit", data=payload, follow_redirects=True)
        open_orders = self.repo.list_open_orders_summary()
        tables = {t["id"]: t for t in self.repo.list_tables()}

        # 3. Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(open_orders), 1)
        self.assertEqual(open_orders[0]["table_number"], 1)
        self.assertEqual(open_orders[0]["subtotal"], 75000.0)
        self.assertEqual(tables[1]["status"], "Đang phục vụ")
        self.assertTrue(
            all(i["kitchen_status"] == "Chờ chế biến" for i in open_orders[0]["items"])
        )

    def test_submit_empty_order_or_missing_table_returns_error(self) -> None:
        # 1. Arrange & 2. Act
        res_no_table = self.client.post(
            "/orders/submit", data={"table_id": "", "qty_M01": "1"}, follow_redirects=True
        )
        res_empty = self.client.post(
            "/orders/submit", data={"table_id": "1", "qty_M01": "0"}, follow_redirects=True
        )

        # 3. Assert
        self.assertIn("chọn số bàn", res_no_table.get_data(as_text=True))
        self.assertIn("chưa có món nào", res_empty.get_data(as_text=True))
        self.assertEqual(len(self.repo.list_open_orders_summary()), 0)

    def test_submit_unavailable_menu_item_is_blocked(self) -> None:
        # 1. Arrange: đánh dấu M02 hết món trong SQLite
        conn = get_connection(self.db_path)
        try:
            conn.execute("UPDATE menu_items SET available = 0 WHERE item_id = 'M02';")
            conn.commit()
        finally:
            conn.close()

        # 2. Act
        response = self.client.post(
            "/orders/submit",
            data={"table_id": "2", "qty_M02": "1"},
            follow_redirects=True,
        )

        # 3. Assert
        self.assertIn("hết món", response.get_data(as_text=True))
        self.assertEqual(len(self.repo.list_open_orders_summary()), 0)

    def test_submit_order_on_occupied_table_is_rejected(self) -> None:
        # 1. Arrange
        self.repo.create_and_submit_order(1, [{"menu_item_id": "M01", "quantity": 1}])

        # 2. Act
        response = self.client.post(
            "/orders/submit",
            data={"table_id": "1", "qty_M02": "1"},
            follow_redirects=True,
        )

        # 3. Assert
        self.assertIn("Đang phục vụ", response.get_data(as_text=True))
        self.assertEqual(len(self.repo.list_open_orders_summary()), 1)


if __name__ == "__main__":
    unittest.main()
