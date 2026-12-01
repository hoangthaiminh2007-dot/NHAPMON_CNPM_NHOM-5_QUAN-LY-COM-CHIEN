"""Blueprint Báo cáo Doanh thu (US-05) & Tra cứu Hóa đơn / Xuất CSV (US-10) — Đặng Tuấn Kiệt."""

from flask import Blueprint, Response, current_app, flash, redirect, render_template, request, url_for

from src.report_service import ReportRepository

report_bp = Blueprint("reports", __name__, url_prefix="/reports")


def _repo() -> ReportRepository:
    return ReportRepository(current_app.config["DATABASE_PATH"])


@report_bp.route("", strict_slashes=False)
@report_bp.route("/", strict_slashes=False)
def index():
    """Hiển thị dashboard doanh thu theo ngày/tháng, Top món bán chạy và bộ lọc khoảng ngày."""
    repo = _repo()
    start_date = request.args.get("start_date", "").strip()
    end_date = request.args.get("end_date", "").strip()

    try:
        report = repo.get_dashboard_report(
            start_date=start_date or None,
            end_date=end_date or None,
        )
    except ValueError as exc:
        flash(str(exc), "error")
        report = repo.get_dashboard_report()

    return render_template(
        "reports/index.html",
        report=report,
        start_date=start_date,
        end_date=end_date,
    )


@report_bp.route("/invoices", strict_slashes=False)
def invoices():
    """Tra cứu lịch sử hóa đơn cũ theo mã hóa đơn, số bàn hoặc ngày thanh toán (US-10)."""
    repo = _repo()
    invoice_id = request.args.get("invoice_id", "").strip()
    table_number = request.args.get("table_number", "").strip()
    paid_date = request.args.get("paid_date", "").strip()

    try:
        found = repo.search_invoices(
            invoice_id=invoice_id or None,
            table_number=table_number or None,
            paid_date=paid_date or None,
        )
    except ValueError as exc:
        flash(str(exc), "error")
        found = repo.search_invoices()

    return render_template(
        "reports/invoices.html",
        invoices=found,
        invoice_id=invoice_id,
        table_number=table_number,
        paid_date=paid_date,
    )


@report_bp.route("/invoices/<int:invoice_id>", strict_slashes=False)
def invoice_detail(invoice_id: int):
    """Xem chi tiết món, giảm giá, phụ thu của một hóa đơn cũ."""
    repo = _repo()
    try:
        invoice = repo.get_invoice_detail(invoice_id)
    except KeyError as exc:
        flash(str(exc), "error")
        return redirect(url_for("reports.invoices"))

    return render_template("reports/invoice_detail.html", invoice=invoice)


@report_bp.route("/export.csv")
def export_csv():
    """Tải báo cáo doanh thu định dạng CSV (UTF-8 BOM mở chuẩn trên Excel)."""
    repo = _repo()
    start_date = request.args.get("start_date", "").strip()
    end_date = request.args.get("end_date", "").strip()

    try:
        csv_bytes = repo.export_revenue_csv(
            start_date=start_date or None,
            end_date=end_date or None,
        )
    except ValueError as exc:
        flash(str(exc), "error")
        return redirect(url_for("reports.index"))

    return Response(
        csv_bytes,
        mimetype="text/csv; charset=utf-8-sig",
        headers={"Content-Disposition": 'attachment; filename="bao_cao_doanh_thu.csv"'},
    )
