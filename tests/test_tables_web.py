"""Unit & Integration Test cho Quản lý bàn ăn & Chuyển bàn (US-07) theo AAA."""

import gc
from pathlib import Path
import tempfile
import unittest

from app import create_app
from src.order_service import OrderRepository


class TestTablesWeb(unittest.TestCase):
    """Kiểm thử CRUD bàn ăn, chặn xóa bàn có đơn và chuyển bàn."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self._tmp.name) / "test_tables.db")
        self.app = create_app({"TESTING": True, "DATABASE_PATH": self.db_path})
        self.client = self.app.test_client()
        self.repo = OrderRepository(self.db_path)

    def tearDown(self) -> None:
        gc.collect()
        self._tmp.cleanup()

    def test_add_and_delete_empty_table(self) -> None:
        # 1. Arrange & 2. Act
        add_res = self.client.post(
            "/orders/tables/add",
            data={"table_number": "10", "capacity": "8"},
            follow_redirects=True,
        )
        tables = {t["table_number"]: t for t in self.repo.list_tables()}
        self.assertIn(10, tables)
        del_res = self.client.post(
            f"/orders/tables/{tables[10]['id']}/delete", follow_redirects=True
        )

        # 3. Assert
        self.assertEqual(add_res.status_code, 200)
        self.assertEqual(del_res.status_code, 200)
        remaining_nums = [t["table_number"] for t in self.repo.list_tables()]
        self.assertNotIn(10, remaining_nums)

    def test_cannot_delete_table_with_open_order(self) -> None:
        # 1. Arrange
        self.repo.create_and_submit_order(1, [{"menu_item_id": "M01", "quantity": 1}])

        # 2. Act
        response = self.client.post("/orders/tables/1/delete", follow_redirects=True)

        # 3. Assert
        self.assertIn("chưa thanh toán", response.get_data(as_text=True))
        table_ids = [t["id"] for t in self.repo.list_tables()]
        self.assertIn(1, table_ids)

    def test_transfer_table_moves_open_order_and_swaps_statuses(self) -> None:
        # 1. Arrange
        self.repo.create_and_submit_order(1, [{"menu_item_id": "M01", "quantity": 2}])

        # 2. Act
        response = self.client.post(
            "/orders/tables/transfer",
            data={"from_table_id": "1", "to_table_id": "3"},
            follow_redirects=True,
        )
        tables = {t["id"]: t for t in self.repo.list_tables()}

        # 3. Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(tables[1]["status"], "Trống")
        self.assertIsNone(tables[1]["open_order_id"])
        self.assertEqual(tables[3]["status"], "Đang phục vụ")
        self.assertIsNotNone(tables[3]["open_order_id"])

    def test_edit_table_updates_number_capacity_and_status(self) -> None:
        # 1. Arrange
        edit_page = self.client.get("/orders/tables?edit=2")
        self.assertEqual(edit_page.status_code, 200)
        self.assertIn("Chỉnh sửa Bàn 02", edit_page.get_data(as_text=True))

        # 2. Act
        response = self.client.post(
            "/orders/tables/2/edit",
            data={"table_number": "22", "capacity": "8", "status": "Chờ thanh toán"},
            follow_redirects=True,
        )
        tables = {t["id"]: t for t in self.repo.list_tables()}

        # 3. Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(tables[2]["table_number"], 22)
        self.assertEqual(tables[2]["capacity"], 8)
        self.assertEqual(tables[2]["status"], "Chờ thanh toán")


if __name__ == "__main__":
    unittest.main()
