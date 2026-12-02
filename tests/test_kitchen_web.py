"""Unit & Integration Test Web + SQLite cho Màn hình Bếp (US-03) theo AAA."""

import gc
from pathlib import Path
import tempfile
import unittest

from app import create_app
from src.database import get_connection
from src.kitchen_service import COOKING, DONE, KitchenRepository, PENDING


class TestKitchenWeb(unittest.TestCase):
    """Kiểm thử hàng đợi FIFO, chuyển trạng thái 1 chiều và chặn nhảy cóc trên SQLite."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self._tmp.name) / "test_kitchen.db")
        self.app = create_app({"TESTING": True, "DATABASE_PATH": self.db_path})
        self.client = self.app.test_client()
        self.repo = KitchenRepository(self.db_path)

        # Tạo sẵn 1 đơn OPEN với 2 phiếu món để kiểm thử độc lập
        conn = get_connection(self.db_path)
        try:
            cur = conn.execute(
                "INSERT INTO orders (table_id, status, created_at) VALUES (1, 'OPEN', '2026-12-01 10:00:00');"
            )
            self.order_id = int(cur.lastrowid)
            cur1 = conn.execute(
                "INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price, note, kitchen_status) "
                "VALUES (?, 'M01', 2, 35000, 'Ít cay', ?);",
                (self.order_id, PENDING),
            )
            self.item1_id = int(cur1.lastrowid)
            cur2 = conn.execute(
                "INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price, note, kitchen_status) "
                "VALUES (?, 'M02', 1, 45000, '', ?);",
                (self.order_id, PENDING),
            )
            self.item2_id = int(cur2.lastrowid)
            conn.commit()
        finally:
            conn.close()

    def tearDown(self) -> None:
        gc.collect()
        self._tmp.cleanup()

    def test_kitchen_lists_tickets_in_fifo_order(self) -> None:
        # 1. Arrange & 2. Act
        tickets = self.repo.list_tickets()
        response = self.client.get("/kitchen")

        # 3. Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual([t["id"] for t in tickets], [self.item1_id, self.item2_id])
        self.assertIn("Ít cay", response.get_data(as_text=True))

    def test_valid_status_transition_pending_to_cooking_to_done(self) -> None:
        # 1. Arrange & 2. Act
        r1 = self.client.post(
            f"/kitchen/items/{self.item1_id}/status",
            data={"new_status": COOKING},
            follow_redirects=True,
        )
        r2 = self.client.post(
            f"/kitchen/items/{self.item1_id}/status",
            data={"new_status": DONE},
            follow_redirects=True,
        )
        tickets = {t["id"]: t for t in self.repo.list_tickets()}

        # 3. Assert
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(tickets[self.item1_id]["kitchen_status"], DONE)

    def test_skip_status_from_pending_to_done_is_blocked(self) -> None:
        # 1. Arrange & 2. Act
        response = self.client.post(
            f"/kitchen/items/{self.item2_id}/status",
            data={"new_status": DONE},
            follow_redirects=True,
        )
        tickets = {t["id"]: t for t in self.repo.list_tickets()}

        # 3. Assert
        self.assertIn("nhảy cóc", response.get_data(as_text=True))
        self.assertEqual(tickets[self.item2_id]["kitchen_status"], PENDING)

    def test_filter_tickets_by_status(self) -> None:
        # 1. Arrange
        self.repo.update_ticket_status(self.item1_id, COOKING)

        # 2. Act
        cooking_only = self.repo.list_tickets(status_filter=COOKING)
        counts = self.repo.get_status_counts()

        # 3. Assert
        self.assertEqual(len(cooking_only), 1)
        self.assertEqual(cooking_only[0]["id"], self.item1_id)
        self.assertEqual(counts[COOKING], 1)
        self.assertEqual(counts[PENDING], 1)


if __name__ == "__main__":
    unittest.main()
    def test_backward_status_from_cooking_to_pending_is_blocked(self) -> None:
        # 1. Arrange: đưa món sang Đang chế biến
        self.repo.update_ticket_status(self.item1_id, COOKING)

        # 2. Act: thử lùi về Chờ chế biến
        with self.assertRaises(ValueError) as ctx:
            self.repo.update_ticket_status(self.item1_id, PENDING)
        tickets = {t["id"]: t for t in self.repo.list_tickets()}

        # 3. Assert: bị chặn và trạng thái giữ nguyên
        self.assertIn("nhảy cóc", str(ctx.exception))
        self.assertEqual(tickets[self.item1_id]["kitchen_status"], COOKING)

    def test_update_status_of_nonexistent_ticket_raises_key_error(self) -> None:
        # 1. Arrange: dùng một id chắc chắn không tồn tại
        missing_id = 999999

        # 2. Act & 3. Assert
        with self.assertRaises(KeyError):
            self.repo.update_ticket_status(missing_id, COOKING)