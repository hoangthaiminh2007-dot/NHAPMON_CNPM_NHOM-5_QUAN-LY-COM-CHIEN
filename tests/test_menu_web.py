"""Unit & Integration Test Web + SQLite cho Quản lý Thực đơn (US-01) theo AAA."""

import gc
from pathlib import Path
import tempfile
import unittest

from app import create_app
from src.menu_service import MenuRepository


class TestMenuWeb(unittest.TestCase):
    """Kiểm thử CRUD, lọc danh mục và khóa hết món trên Flask + SQLite."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self._tmp.name) / "test_menu.db")
        self.app = create_app({"TESTING": True, "DATABASE_PATH": self.db_path})
        self.client = self.app.test_client()
        self.repo = MenuRepository(self.db_path)

    def tearDown(self) -> None:
        gc.collect()
        self._tmp.cleanup()

    def test_add_menu_item_persists_in_sqlite(self) -> None:
        # 1. Arrange
        payload = {
            "item_id": "M09",
            "name": "Cơm chiên cá mặn",
            "price": "52000",
            "category": "Cơm chiên",
            "image_url": "",
            "available": "1",
        }

        # 2. Act
        response = self.client.post("/menu/add", data=payload, follow_redirects=True)
        saved = self.repo.get_item("M09")

        # 3. Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(saved.name, "Cơm chiên cá mặn")
        self.assertEqual(saved.price, 52000.0)
        self.assertTrue(saved.available)

    def test_add_duplicate_name_or_invalid_price_shows_error(self) -> None:
        # 1. Arrange
        bad_price = {
            "item_id": "M10",
            "name": "Cơm chiên giá âm",
            "price": "0",
            "category": "Cơm chiên",
            "available": "1",
        }
        dup_name = {
            "item_id": "M11",
            "name": "Cơm chiên Dương Châu",
            "price": "40000",
            "category": "Cơm chiên",
            "available": "1",
        }

        # 2. Act
        res_price = self.client.post("/menu/add", data=bad_price, follow_redirects=True)
        res_dup = self.client.post("/menu/add", data=dup_name, follow_redirects=True)

        # 3. Assert
        self.assertIn("lớn hơn 0", res_price.get_data(as_text=True))
        self.assertIn("đã tồn tại", res_dup.get_data(as_text=True))

    def test_toggle_availability_marks_item_unavailable(self) -> None:
        # 1. Arrange
        before = self.repo.get_item("M01")
        self.assertTrue(before.available)

        # 2. Act
        response = self.client.post("/menu/M01/toggle", follow_redirects=True)
        after = self.repo.get_item("M01")

        # 3. Assert
        self.assertEqual(response.status_code, 200)
        self.assertFalse(after.available)

    def test_edit_and_delete_menu_item(self) -> None:
        # 1. Arrange
        self.repo.add_item("M20", "Cơm chiên trứng", 30000, "Cơm chiên")

        # 2. Act
        edit_res = self.client.post(
            "/menu/M20/edit",
            data={
                "name": "Cơm chiên trứng ốp la",
                "price": "35000",
                "category": "Cơm chiên",
                "available": "1",
            },
            follow_redirects=True,
        )
        updated = self.repo.get_item("M20")
        del_res = self.client.post("/menu/M20/delete", follow_redirects=True)

        # 3. Assert
        self.assertEqual(edit_res.status_code, 200)
        self.assertEqual(updated.name, "Cơm chiên trứng ốp la")
        self.assertEqual(updated.price, 35000.0)
        self.assertEqual(del_res.status_code, 200)
        with self.assertRaises(KeyError):
            self.repo.get_item("M20")

    def test_filter_menu_by_category_and_status(self) -> None:
        # 1. Arrange
        self.repo.toggle_availability("M02")  # Đánh dấu M02 hết món

        # 2. Act
        res_drinks = self.client.get("/menu?category=%C4%90%E1%BB%93%20u%E1%BB%91ng")
        res_unavail = self.client.get("/menu?status=unavailable")

        # 3. Assert
        drinks_html = res_drinks.get_data(as_text=True)
        unavail_html = res_unavail.get_data(as_text=True)
        self.assertIn("Trà đá", drinks_html)
        self.assertNotIn("Cơm chiên Dương Châu", drinks_html)
        self.assertIn("Cơm chiên hải sản", unavail_html)
        self.assertNotIn("Trà đá", unavail_html)


if __name__ == "__main__":
    unittest.main()
