"""Module báo cáo doanh thu, tra cứu hóa đơn và xuất CSV (Issue #5 + US-05 + US-10)."""

import csv
from dataclasses import dataclass
from datetime import date, datetime
import io
from pathlib import Path
from typing import Any, Callable, Mapping, Optional, Sequence, Union

from src.database import get_connection

DateInput = Union[str, date, datetime]


@dataclass
class RevenueSummary:
    """Lưu kết quả thống kê doanh thu theo từng kỳ (ngày hoặc tháng)."""

    period: str
    order_count: int
    item_count: int
    total_revenue: float


class ReportService:
    """Xử lý tính tổng doanh thu, lọc đơn theo ngày và xuất báo cáo (giữ tương thích Chương 4)."""

    @staticmethod
    def _parse_date(value: Any, field_name: str = "Ngày") -> date:
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, date):
            return value
        if isinstance(value, str):
            cleaned = value.strip()
            if not cleaned:
                raise ValueError(f"{field_name} không được để trống.")
            if len(cleaned) == 10:
                try:
                    return datetime.strptime(cleaned, "%Y-%m-%d").date()
                except ValueError as exc:
                    raise ValueError(
                        f"{field_name} không đúng định dạng YYYY-MM-DD: '{value}'."
                    ) from exc
            try:
                return datetime.fromisoformat(cleaned).date()
            except ValueError as exc:
                raise ValueError(
                    f"{field_name} không đúng định dạng YYYY-MM-DD: '{value}'."
                ) from exc
        raise ValueError(f"{field_name} có kiểu dữ liệu không hợp lệ.")

    @classmethod
    def _validate_date_range(
        cls, start_date: Any, end_date: Any
    ) -> tuple[date, date]:
        if start_date is None or end_date is None:
            raise ValueError("Ngày bắt đầu và ngày kết thúc không được để trống.")
        parsed_start = cls._parse_date(start_date, "Ngày bắt đầu")
        parsed_end = cls._parse_date(end_date, "Ngày kết thúc")
        if parsed_start > parsed_end:
            raise ValueError("Ngày bắt đầu không được lớn hơn ngày kết thúc!")
        return parsed_start, parsed_end

    @staticmethod
    def _extract_valid_amount(order: Mapping[str, Any]) -> float:
        amount = order.get("amount", 0.0)
        if amount is None or isinstance(amount, bool) or not isinstance(amount, (int, float)):
            raise ValueError("Số tiền đơn hàng không hợp lệ.")
        if amount < 0:
            raise ValueError("Số tiền đơn hàng không được âm.")
        return float(amount)

    @staticmethod
    def _extract_item_count(order: Mapping[str, Any]) -> int:
        if "item_count" in order and order["item_count"] is not None:
            count = order["item_count"]
            if isinstance(count, bool) or not isinstance(count, int) or count < 0:
                raise ValueError("Số lượng món không hợp lệ.")
            return count

        items = order.get("items")
        if isinstance(items, (list, tuple)):
            total_items = 0
            for item in items:
                qty = item.get("quantity", 1) if isinstance(item, Mapping) else getattr(item, "quantity", 1)
                if isinstance(qty, bool) or not isinstance(qty, int) or qty < 0:
                    raise ValueError("Số lượng món không hợp lệ.")
                total_items += qty
            return total_items

        return 0

    @staticmethod
    def _format_vnd(amount: float) -> str:
        if amount.is_integer():
            return f"{amount:,.0f}"
        return f"{amount:,.2f}"

    def calculate_total_revenue(
        self, orders: Optional[Sequence[Mapping[str, Any]]]
    ) -> float:
        """Tính tổng doanh thu từ các đơn hàng có trạng thái COMPLETED."""
        if not orders:
            return 0.0

        total = 0.0
        for order in orders:
            if order.get("status") == "COMPLETED":
                total += self._extract_valid_amount(order)
        return total

    def filter_orders_by_date(
        self,
        orders: Optional[Sequence[Mapping[str, Any]]],
        start_date: DateInput,
        end_date: DateInput,
    ) -> list[Mapping[str, Any]]:
        """Lọc danh sách đơn hàng nằm trong khoảng [start_date, end_date]."""
        parsed_start, parsed_end = self._validate_date_range(start_date, end_date)
        if not orders:
            return []

        result: list[Mapping[str, Any]] = []
        for order in orders:
            raw_date = order.get("created_date")
            if raw_date is None or (isinstance(raw_date, str) and not raw_date.strip()):
                continue
            order_date = self._parse_date(raw_date, "Ngày tạo đơn")
            if parsed_start <= order_date <= parsed_end:
                result.append(order)
        return result

    def _summarize_by_period(
        self,
        orders: Optional[Sequence[Mapping[str, Any]]],
        period_formatter: Callable[[date], str],
        start_date: Optional[DateInput] = None,
        end_date: Optional[DateInput] = None,
    ) -> list[RevenueSummary]:
        if (start_date is None) != (end_date is None):
            raise ValueError("Cần cung cấp đầy đủ cả ngày bắt đầu và ngày kết thúc.")

        target_orders: Sequence[Mapping[str, Any]]
        if start_date is not None and end_date is not None:
            target_orders = self.filter_orders_by_date(orders, start_date, end_date)
        else:
            target_orders = orders or []

        buckets: dict[str, dict[str, Any]] = {}
        for order in target_orders:
            if order.get("status") != "COMPLETED":
                continue

            raw_date = order.get("created_date")
            if raw_date is None or (isinstance(raw_date, str) and not raw_date.strip()):
                raise ValueError("Đơn hàng đã thanh toán thiếu ngày tạo.")

            order_date = self._parse_date(raw_date, "Ngày tạo đơn")
            period_key = period_formatter(order_date)
            amount = self._extract_valid_amount(order)
            item_count = self._extract_item_count(order)

            if period_key not in buckets:
                buckets[period_key] = {
                    "order_count": 0,
                    "item_count": 0,
                    "total_revenue": 0.0,
                }
            buckets[period_key]["order_count"] += 1
            buckets[period_key]["item_count"] += item_count
            buckets[period_key]["total_revenue"] += amount

        return [
            RevenueSummary(
                period=period,
                order_count=buckets[period]["order_count"],
                item_count=buckets[period]["item_count"],
                total_revenue=buckets[period]["total_revenue"],
            )
            for period in sorted(buckets)
        ]

    def summarize_daily_revenue(
        self,
        orders: Optional[Sequence[Mapping[str, Any]]],
        start_date: Optional[DateInput] = None,
        end_date: Optional[DateInput] = None,
    ) -> list[RevenueSummary]:
        """Tổng hợp số đơn, số lượng món và doanh thu các đơn COMPLETED theo từng ngày."""
        return self._summarize_by_period(
            orders,
            lambda d: d.strftime("%Y-%m-%d"),
            start_date=start_date,
            end_date=end_date,
        )

    def summarize_monthly_revenue(
        self,
        orders: Optional[Sequence[Mapping[str, Any]]],
        start_date: Optional[DateInput] = None,
        end_date: Optional[DateInput] = None,
    ) -> list[RevenueSummary]:
        """Tổng hợp số đơn, số lượng món và doanh thu các đơn COMPLETED theo từng tháng."""
        return self._summarize_by_period(
            orders,
            lambda d: d.strftime("%Y-%m"),
            start_date=start_date,
            end_date=end_date,
        )

    def generate_revenue_report(
        self,
        orders: Optional[Sequence[Mapping[str, Any]]],
        start_date: Optional[DateInput] = None,
        end_date: Optional[DateInput] = None,
    ) -> str:
        """Tạo báo cáo doanh thu dạng văn bản trực quan theo ngày."""
        summaries = self.summarize_daily_revenue(
            orders, start_date=start_date, end_date=end_date
        )

        lines = ["===== BAO CAO DOANH THU QUAN COM CHIEN ====="]
        if start_date is not None and end_date is not None:
            parsed_start, parsed_end = self._validate_date_range(start_date, end_date)
            lines.append(
                f"Ky bao cao: {parsed_start.isoformat()} -> {parsed_end.isoformat()}"
            )

        if not summaries:
            lines.append("Khong co hoa don da thanh toan.")
        else:
            for row in summaries:
                lines.append(
                    f"{row.period} | Don: {row.order_count} | "
                    f"Mon: {row.item_count} | "
                    f"Doanh thu: {self._format_vnd(row.total_revenue)} VND"
                )

        total_orders = sum(row.order_count for row in summaries)
        total_items = sum(row.item_count for row in summaries)
        grand_total = sum(row.total_revenue for row in summaries)

        lines.append("-----------------------------------------")
        lines.append(f"TONG SO DON: {total_orders}")
        lines.append(f"TONG SO MON: {total_items}")
        lines.append(f"TONG DOANH THU: {self._format_vnd(grand_total)} VND")
        lines.append("=========================================")
        return "\n".join(lines)


class ReportRepository:
    """Tầng truy xuất SQLite cho Thống kê Doanh thu (US-05) & Lịch sử HĐ/CSV (US-10)."""

    def __init__(self, db_path: Union[str, Path]) -> None:
        self.db_path = db_path
        self._service = ReportService()

    @staticmethod
    def _build_date_filter(
        start_date: Optional[str], end_date: Optional[str]
    ) -> tuple[str, list[Any]]:
        clean_start = start_date.strip() if isinstance(start_date, str) else ""
        clean_end = end_date.strip() if isinstance(end_date, str) else ""

        if not clean_start and not clean_end:
            return "", []
        if not clean_start or not clean_end:
            raise ValueError("Cần nhập đầy đủ cả ngày bắt đầu và ngày kết thúc.")

        parsed_start, parsed_end = ReportService._validate_date_range(clean_start, clean_end)
        return (
            "AND substr(inv.paid_at, 1, 10) BETWEEN ? AND ?",
            [parsed_start.isoformat(), parsed_end.isoformat()],
        )

    def get_dashboard_report(
        self, start_date: Optional[str] = None, end_date: Optional[str] = None
    ) -> dict[str, Any]:
        """Tổng hợp KPI, doanh thu ngày/tháng và Top món bán chạy từ SQLite."""
        date_clause, params = self._build_date_filter(start_date, end_date)
        conn = get_connection(self.db_path)
        try:
            invoice_rows = conn.execute(
                f"""
                SELECT
                    inv.id,
                    inv.order_id,
                    inv.subtotal,
                    inv.discount,
                    inv.surcharge,
                    inv.total_amount,
                    inv.payment_method,
                    inv.paid_at,
                    o.status,
                    COALESCE((
                        SELECT SUM(oi.quantity) FROM order_items oi WHERE oi.order_id = inv.order_id
                    ), 0) AS item_count
                FROM invoices inv
                JOIN orders o ON o.id = inv.order_id
                WHERE o.status = 'COMPLETED'
                {date_clause}
                ORDER BY inv.paid_at ASC;
                """,
                params,
            ).fetchall()

            order_dicts = [
                {
                    "status": row["status"],
                    "amount": float(row["total_amount"]),
                    "item_count": int(row["item_count"]),
                    "created_date": str(row["paid_at"])[:10],
                }
                for row in invoice_rows
            ]

            daily_summaries = self._service.summarize_daily_revenue(order_dicts)
            monthly_summaries = self._service.summarize_monthly_revenue(order_dicts)

            top_rows = conn.execute(
                f"""
                SELECT
                    m.item_id,
                    m.name AS dish_name,
                    m.category,
                    SUM(oi.quantity) AS total_qty,
                    SUM(oi.quantity * oi.unit_price) AS gross_revenue
                FROM order_items oi
                JOIN orders o ON o.id = oi.order_id
                JOIN invoices inv ON inv.order_id = o.id
                JOIN menu_items m ON m.item_id = oi.menu_item_id
                WHERE o.status = 'COMPLETED'
                {date_clause}
                GROUP BY m.item_id, m.name, m.category
                ORDER BY total_qty DESC, gross_revenue DESC
                LIMIT 10;
                """,
                params,
            ).fetchall()

            total_orders = len(invoice_rows)
            total_items = sum(int(r["item_count"]) for r in invoice_rows)
            total_revenue = sum(float(r["total_amount"]) for r in invoice_rows)
            total_discount = sum(float(r["discount"]) for r in invoice_rows)
            total_surcharge = sum(float(r["surcharge"]) for r in invoice_rows)
            avg_order = round(total_revenue / total_orders, 2) if total_orders > 0 else 0.0
            max_daily = max((d.total_revenue for d in daily_summaries), default=0.0)

            return {
                "total_orders": total_orders,
                "total_items": total_items,
                "total_revenue": total_revenue,
                "total_discount": total_discount,
                "total_surcharge": total_surcharge,
                "avg_order_value": avg_order,
                "daily_summaries": daily_summaries,
                "monthly_summaries": monthly_summaries,
                "max_daily_revenue": max_daily,
                "top_items": [dict(r) for r in top_rows],
            }
        finally:
            conn.close()

    # ----- US-10: Tra cứu lịch sử hóa đơn & Xuất CSV -----

    def search_invoices(
        self,
        invoice_id: Optional[str] = None,
        table_number: Optional[str] = None,
        paid_date: Optional[str] = None,
    ) -> list[dict[str, Any]]:
        """Tìm kiếm hóa đơn đã thanh toán theo mã HĐ, số bàn hoặc ngày thanh toán."""
        conditions = ["o.status = 'COMPLETED'"]
        params: list[Any] = []

        if invoice_id and str(invoice_id).strip():
            raw_id = str(invoice_id).strip().lstrip("#")
            try:
                conditions.append("inv.id = ?")
                params.append(int(raw_id))
            except ValueError as exc:
                raise ValueError("Mã hóa đơn phải là số nguyên.") from exc

        if table_number and str(table_number).strip():
            try:
                conditions.append("dt.table_number = ?")
                params.append(int(str(table_number).strip()))
            except ValueError as exc:
                raise ValueError("Số bàn phải là số nguyên.") from exc

        if paid_date and str(paid_date).strip():
            parsed = ReportService._parse_date(paid_date, "Ngày thanh toán")
            conditions.append("substr(inv.paid_at, 1, 10) = ?")
            params.append(parsed.isoformat())

        where_clause = " AND ".join(conditions)
        conn = get_connection(self.db_path)
        try:
            rows = conn.execute(
                f"""
                SELECT
                    inv.id, inv.order_id, dt.table_number, inv.subtotal,
                    inv.discount, inv.surcharge, inv.total_amount,
                    inv.amount_received, inv.change_amount,
                    inv.payment_method, inv.paid_at
                FROM invoices inv
                JOIN orders o ON o.id = inv.order_id
                JOIN dining_tables dt ON dt.id = o.table_id
                WHERE {where_clause}
                ORDER BY inv.paid_at DESC, inv.id DESC;
                """,
                params,
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def get_invoice_detail(self, invoice_id: int) -> dict[str, Any]:
        """Xem chi tiết một hóa đơn cũ kèm danh sách món đã gọi."""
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
            return {
                **dict(inv),
                "items": [{**dict(i), "line_total": i["quantity"] * i["unit_price"]} for i in items],
            }
        finally:
            conn.close()

    def export_revenue_csv(
        self, start_date: Optional[str] = None, end_date: Optional[str] = None
    ) -> bytes:
        """Xuất báo cáo hóa đơn doanh thu dạng UTF-8 BOM (mở chuẩn tiếng Việt trên Excel)."""
        date_clause, params = self._build_date_filter(start_date, end_date)
        conn = get_connection(self.db_path)
        try:
            rows = conn.execute(
                f"""
                SELECT
                    inv.id,
                    inv.paid_at,
                    dt.table_number,
                    inv.payment_method,
                    inv.subtotal,
                    inv.discount,
                    inv.surcharge,
                    inv.total_amount
                FROM invoices inv
                JOIN orders o ON o.id = inv.order_id
                JOIN dining_tables dt ON dt.id = o.table_id
                WHERE o.status = 'COMPLETED'
                {date_clause}
                ORDER BY inv.paid_at ASC, inv.id ASC;
                """,
                params,
            ).fetchall()
        finally:
            conn.close()

        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(
            [
                "Mã hóa đơn",
                "Thời điểm thanh toán",
                "Số bàn",
                "Phương thức",
                "Tạm tính (VND)",
                "Giảm giá (VND)",
                "Phụ thu (VND)",
                "Tổng thanh toán (VND)",
            ]
        )
        for r in rows:
            writer.writerow(
                [
                    f"#{r['id']}",
                    r["paid_at"],
                    f"Bàn {r['table_number']}",
                    r["payment_method"],
                    int(r["subtotal"]),
                    int(r["discount"]),
                    int(r["surcharge"]),
                    int(r["total_amount"]),
                ]
            )
        return buffer.getvalue().encode("utf-8-sig")
