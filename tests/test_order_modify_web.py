"""Unit & Integration Test cho Gọi thêm & Hủy món trong đơn đang mở (US-08) theo AAA."""

import gc
from pathlib import Path
import tempfile
import unittest

from app import create_app
from src.database import get_connection
from src.kitchen_service import COOKING, KitchenRepository, PENDING


class TestOrderModifyWeb(unittest.TestCase):
    """Kiểm thử gọi thêm món, hủy món Chờ chế biến và khóa hủy khi đang nấu."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self._tmp.name) / "test_order_modify.db")
        self.app = create_app({"TESTING": True, "DATABASE_PATH": self.db_path})
        self.client = self.app.test_client()
        self.repo = KitchenRepository(self.db_path)

        conn = get_connection(self.db_path)
        try:
            cur = conn.execute("INSERT INTO orders (table_id, status) VALUES (2, 'OPEN');")
            self.order_id = int(cur.lastrowid)
            cur_item = conn.execute(
                "INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price, note, kitchen_status) "
                "VALUES (?, 'M01', 1, 35000, '', ?);",
                (self.order_id, PENDING),
            )
            self.item_id = int(cur_item.lastrowid)
            conn.commit()
        finally:
            conn.close()

    def tearDown(self) -> None:
        gc.collect()
        self._tmp.cleanup()

    def test_add_extra_item_to_open_order_pushes_to_kitchen(self) -> None:
        # 1. Arrange & 2. Act
        response = self.client.post(
            f"/kitchen/orders/{self.order_id}/add-item",
            data={"menu_item_id": "M03", "quantity": "2", "note": "Thêm trứng"},
            follow_redirects=True,
        )
        orders = self.repo.list_open_orders_for_modify()

        # 3. Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(orders[0]["items"]), 2)
        self.assertEqual(orders[0]["subtotal"], 35000.0 + 2 * 48000.0)

    def test_cancel_pending_item_succeeds_and_updates_subtotal(self) -> None:
        # 1. Arrange
        self.repo.add_item_to_open_order(self.order_id, "D01", 2)

        # 2. Act
        response = self.client.post(
            f"/kitchen/items/{self.item_id}/cancel", follow_redirects=True
        )
        orders = self.repo.list_open_orders_for_modify()

        # 3. Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(orders[0]["items"]), 1)
        self.assertEqual(orders[0]["subtotal"], 10000.0)

    def test_cancel_cooking_item_is_blocked(self) -> None:
        # 1. Arrange: bếp đã bắt đầu nấu món
        self.repo.update_ticket_status(self.item_id, COOKING)

        # 2. Act
        response = self.client.post(
            f"/kitchen/items/{self.item_id}/cancel", follow_redirects=True
        )
        orders = self.repo.list_open_orders_for_modify()

        # 3. Assert
        self.assertIn("Không thể hủy món", response.get_data(as_text=True))
        self.assertEqual(len(orders[0]["items"]), 1)


if __name__ == "__main__":
    unittest.main()
