"""Kiểm thử End-to-End (S1-INT) xuyên suốt 4 vai trò và các phân hệ đã tích hợp trên Sprint 1."""

import gc
from pathlib import Path
import tempfile
import unittest

from app import create_app
from src.database import get_connection
from src.kitchen_service import COOKING, DONE, PENDING
from src.menu_service import MenuRepository


class TestE2EFlow(unittest.TestCase):
    """Kiểm thử luồng nghiệp vụ liên thông: Thực đơn -> Gọi thêm/Hủy món -> Bếp -> Thanh toán -> Báo cáo & CSV."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self._tmp.name) / "test_e2e.db")
        self.app = create_app(
            {
                "TESTING": True,
                "AUTH_REQUIRED": True,
                "DATABASE_PATH": self.db_path,
            }
        )
        self.client = self.app.test_client()

    def tearDown(self) -> None:
        gc.collect()
        self._tmp.cleanup()

    def _login(self, username: str, password: str) -> None:
        response = self.client.post(
            "/login",
            data={"username": username, "password": password},
            follow_redirects=False,
        )
        self.assertEqual(response.status_code, 302)

    def _logout(self) -> None:
        response = self.client.post("/logout", follow_redirects=False)
        self.assertEqual(response.status_code, 302)

    def test_full_restaurant_flow_across_four_roles(self) -> None:
        """Kiểm thử 1 mạch: Admin (Menu) -> Waiter (Đặt món /orders & Thêm món) -> Kitchen -> Cashier -> Admin (Report & CSV)."""
        # 1. Arrange & Act — Bước 1: Chủ quán (admin) thêm món M04 và đánh dấu M03 hết món
        self._login("admin", "admin123")
        add_menu_res = self.client.post(
            "/menu/add",
            data={
                "item_id": "M04",
                "name": "Cơm chiên cá mặn",
                "price": "55000",
                "category": "Cơm chiên",
                "image_url": "",
                "available": "1",
            },
            follow_redirects=True,
        )
        toggle_res = self.client.post("/menu/M03/toggle", follow_redirects=True)
        menu_page = self.client.get("/menu")
        self._logout()

        menu_repo = MenuRepository(self.db_path)
        m04 = menu_repo.get_item("M04")
        m03 = menu_repo.get_item("M03")
        self.assertEqual(add_menu_res.status_code, 200)
        self.assertEqual(toggle_res.status_code, 200)
        self.assertIn("Cơm chiên cá mặn", menu_page.get_data(as_text=True))
        self.assertTrue(m04.available)
        self.assertFalse(m03.available)

        # Bước 2: Phục vụ (waiter) bị chặn 403 ở /menu & /reports; đặt món qua POST /orders/submit và gọi thêm món (US-08)
        self._login("waiter", "waiter123")
        self.assertEqual(self.client.get("/menu").status_code, 403)
        self.assertEqual(self.client.get("/reports").status_code, 403)
        self.assertEqual(self.client.get("/orders").status_code, 200)

        submit_res = self.client.post(
            "/orders/submit",
            data={"table_id": "1", "qty_M04": "1", "note_M04": "Ít cay"},
            follow_redirects=True,
        )
        self.assertEqual(submit_res.status_code, 200)

        conn = get_connection(self.db_path)
        try:
            table_row = conn.execute(
                "SELECT status FROM dining_tables WHERE id = 1;"
            ).fetchone()
            self.assertEqual(table_row["status"], "Đang phục vụ")
            order_row = conn.execute(
                "SELECT id, waiter_id FROM orders WHERE table_id = 1 AND status = 'OPEN';"
            ).fetchone()
            self.assertIsNotNone(order_row)
            self.assertIsNotNone(order_row["waiter_id"])
            order_id = int(order_row["id"])
            item_row = conn.execute(
                "SELECT id FROM order_items WHERE order_id = ? AND menu_item_id = 'M04';",
                (order_id,),
            ).fetchone()
            self.assertIsNotNone(item_row)
            m04_item_id = int(item_row["id"])
        finally:
            conn.close()

        add_extra_res = self.client.post(
            f"/kitchen/orders/{order_id}/add-item",
            data={"menu_item_id": "D01", "quantity": "1", "note": ""},
            follow_redirects=True,
        )
        self.assertEqual(add_extra_res.status_code, 200)
        self._logout()

        conn = get_connection(self.db_path)
        try:
            d01_row = conn.execute(
                "SELECT id FROM order_items WHERE order_id = ? AND menu_item_id = 'D01';",
                (order_id,),
            ).fetchone()
            self.assertIsNotNone(d01_row)
            d01_item_id = int(d01_row["id"])
        finally:
            conn.close()

        # Bước 3: Bếp (kitchen) chế biến M04 -> Hoàn thành; chặn hủy M04; hủy D01 còn Chờ chế biến
        self._login("kitchen", "kitchen123")
        kitchen_page = self.client.get("/kitchen")
        self.assertEqual(kitchen_page.status_code, 200)
        self.assertIn("Cơm chiên cá mặn", kitchen_page.get_data(as_text=True))

        self.client.post(
            f"/kitchen/items/{m04_item_id}/status",
            data={"new_status": COOKING},
            follow_redirects=True,
        )
        self.client.post(
            f"/kitchen/items/{m04_item_id}/status",
            data={"new_status": DONE},
            follow_redirects=True,
        )

        blocked_cancel = self.client.post(
            f"/kitchen/items/{m04_item_id}/cancel",
            follow_redirects=True,
        )
        ok_cancel = self.client.post(
            f"/kitchen/items/{d01_item_id}/cancel",
            follow_redirects=True,
        )
        self.assertIn("Không thể hủy món", blocked_cancel.get_data(as_text=True))
        self.assertEqual(ok_cancel.status_code, 200)
        self._logout()

        conn = get_connection(self.db_path)
        try:
            remaining = conn.execute(
                "SELECT id, kitchen_status FROM order_items WHERE order_id = ?;",
                (order_id,),
            ).fetchall()
            self.assertEqual(len(remaining), 1)
            self.assertEqual(remaining[0]["id"], m04_item_id)
            self.assertEqual(remaining[0]["kitchen_status"], DONE)
        finally:
            conn.close()

        # Bước 4: Thu ngân (cashier) thanh toán giảm 10% + phụ thu 5,000đ (55,000 - 5,500 + 5,000 = 54,500đ)
        self._login("cashier", "cashier123")
        checkout_res = self.client.post(
            f"/billing/checkout/{order_id}",
            data={
                "payment_method": "Tiền mặt",
                "amount_received": "100000",
                "discount_type": "percent",
                "discount_value": "10",
                "surcharge": "5000",
            },
            follow_redirects=True,
        )
        self.assertEqual(checkout_res.status_code, 200)
        self.assertIn("54,500đ", checkout_res.get_data(as_text=True))
        self._logout()

        conn = get_connection(self.db_path)
        try:
            order_status = conn.execute(
                "SELECT status FROM orders WHERE id = ?;", (order_id,)
            ).fetchone()["status"]
            table_status = conn.execute(
                "SELECT status FROM dining_tables WHERE id = 1;"
            ).fetchone()["status"]
            inv_row = conn.execute(
                "SELECT id, total_amount FROM invoices WHERE order_id = ?;",
                (order_id,),
            ).fetchone()
            self.assertEqual(order_status, "COMPLETED")
            self.assertEqual(table_status, "Trống")
            self.assertIsNotNone(inv_row)
            self.assertEqual(inv_row["total_amount"], 54500.0)
        finally:
            conn.close()

        # Bước 5: Chủ quán (admin) xem báo cáo doanh thu, tra cứu hóa đơn & xuất CSV UTF-8 BOM
        self._login("admin", "admin123")
        report_res = self.client.get("/reports")
        invoices_res = self.client.get("/reports/invoices")
        csv_res = self.client.get("/reports/export.csv")
        self._logout()

        # 3. Assert
        self.assertEqual(report_res.status_code, 200)
        self.assertIn("54,500", report_res.get_data(as_text=True))
        self.assertEqual(invoices_res.status_code, 200)
        self.assertEqual(csv_res.status_code, 200)
        self.assertTrue(csv_res.data.startswith(b"\xef\xbb\xbf"))
        self.assertIn("54500", csv_res.data.decode("utf-8-sig"))


if __name__ == "__main__":
    unittest.main()
