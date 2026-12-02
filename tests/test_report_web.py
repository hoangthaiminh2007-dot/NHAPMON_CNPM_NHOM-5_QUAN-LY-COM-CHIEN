"""Unit & Integration Test Web + SQLite cho Báo cáo Doanh thu (US-05) & Lịch sử HĐ/CSV (US-10) theo AAA."""

import gc
from pathlib import Path
import tempfile
import unittest

from app import create_app
from src.database import get_connection
from src.report_service import ReportRepository


class TestReportWeb(unittest.TestCase):
    """Kiểm thử dashboard doanh thu, top món bán chạy, lọc ngày, tra cứu HĐ và xuất CSV."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self._tmp.name) / "test_report.db")
        self.app = create_app({"TESTING": True, "DATABASE_PATH": self.db_path})
        self.client = self.app.test_client()
        self.repo = ReportRepository(self.db_path)

        # Tạo 2 hóa đơn COMPLETED khác ngày để kiểm thử thống kê & lọc
        conn = get_connection(self.db_path)
        try:
            cur1 = conn.execute("INSERT INTO orders (table_id, status) VALUES (1, 'COMPLETED');")
            o1 = int(cur1.lastrowid)
            conn.execute(
                "INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price) VALUES (?, 'M01', 3, 35000);",
                (o1,),
            )
            inv1 = conn.execute(
                "INSERT INTO invoices (order_id, subtotal, discount, surcharge, total_amount, amount_received, change_amount, payment_method, paid_at) "
                "VALUES (?, 105000, 5000, 0, 100000, 100000, 0, 'Tiền mặt', '2026-12-01 12:00:00');",
                (o1,),
            )
            self.inv1_id = int(inv1.lastrowid)

            cur2 = conn.execute("INSERT INTO orders (table_id, status) VALUES (2, 'COMPLETED');")
            o2 = int(cur2.lastrowid)
            conn.execute(
                "INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price) VALUES (?, 'M02', 2, 45000);",
                (o2,),
            )
            inv2 = conn.execute(
                "INSERT INTO invoices (order_id, subtotal, discount, surcharge, total_amount, amount_received, change_amount, payment_method, paid_at) "
                "VALUES (?, 90000, 0, 5000, 95000, 95000, 0, 'Chuyển khoản', '2026-12-03 18:30:00');",
                (o2,),
            )
            self.inv2_id = int(inv2.lastrowid)
            conn.commit()
        finally:
            conn.close()

    def tearDown(self) -> None:
        gc.collect()
        self._tmp.cleanup()

    def test_dashboard_aggregates_revenue_and_top_items(self) -> None:
        # 1. Arrange & 2. Act
        report = self.repo.get_dashboard_report()
        response = self.client.get("/reports")

        # 3. Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(report["total_orders"], 2)
        self.assertEqual(report["total_items"], 5)
        self.assertEqual(report["total_revenue"], 195000.0)
        self.assertEqual(report["top_items"][0]["item_id"], "M01")
        self.assertEqual(report["top_items"][0]["total_qty"], 3)

    def test_date_range_filter_and_invalid_range_error(self) -> None:
        # 1. Arrange & 2. Act
        filtered = self.repo.get_dashboard_report("2026-12-01", "2026-12-01")
        bad_res = self.client.get("/reports?start_date=2026-12-05&end_date=2026-12-01")

        # 3. Assert
        self.assertEqual(filtered["total_orders"], 1)
        self.assertEqual(filtered["total_revenue"], 100000.0)
        self.assertIn("không được lớn hơn", bad_res.get_data(as_text=True))

    def test_search_invoices_and_view_detail(self) -> None:
        # 1. Arrange & 2. Act
        by_table = self.repo.search_invoices(table_number="2")
        detail_res = self.client.get(f"/reports/invoices/{self.inv1_id}")

        # 3. Assert
        self.assertEqual(len(by_table), 1)
        self.assertEqual(by_table[0]["id"], self.inv2_id)
        self.assertEqual(detail_res.status_code, 200)
        self.assertIn("Cơm chiên Dương Châu", detail_res.get_data(as_text=True))

    def test_export_csv_returns_utf8_bom_content(self) -> None:
        # 1. Arrange & 2. Act
        response = self.client.get("/reports/export.csv?start_date=2026-12-01&end_date=2026-12-03")
        raw = response.data

        # 3. Assert
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response.content_type)
        self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
        decoded = raw.decode("utf-8-sig")
        self.assertIn("Mã hóa đơn", decoded)
        self.assertIn("100000", decoded)
        self.assertIn("95000", decoded)


if __name__ == "__main__":
    unittest.main()
