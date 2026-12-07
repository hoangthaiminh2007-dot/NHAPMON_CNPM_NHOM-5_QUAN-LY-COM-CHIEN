"""Blueprint Thanh toán & Xuất hóa đơn (US-04) + Giảm giá/Phụ thu (US-09) — Đào Hữu Thiện."""

from flask import Blueprint, current_app, flash, g, redirect, render_template, request, url_for

from src.billing_service import BillingRepository, VALID_PAYMENT_METHODS

billing_bp = Blueprint("billing", __name__, url_prefix="/billing")


def _repo() -> BillingRepository:
    return BillingRepository(current_app.config["DATABASE_PATH"])


@billing_bp.route("", strict_slashes=False)
@billing_bp.route("/", strict_slashes=False)
def index():
    """Hiển thị danh sách bàn cần thanh toán, tính giảm giá/phụ thu và hóa đơn gần đây."""
    repo = _repo()
    open_orders = repo.list_open_orders()
    recent_invoices = repo.list_recent_invoices(limit=10)
    return render_template(
        "billing/index.html",
        open_orders=open_orders,
        recent_invoices=recent_invoices,
        payment_methods=VALID_PAYMENT_METHODS,
    )


@billing_bp.route("/checkout/<int:order_id>", methods=["POST"])
def checkout(order_id: int):
    """Xác nhận thanh toán, lưu hóa đơn và chuyển sang trang xem/in hóa đơn."""
    repo = _repo()
    current_user = getattr(g, "current_user", None)
    cashier_id = current_user["id"] if isinstance(current_user, dict) else None

    try:
        result = repo.checkout_order(
            order_id=order_id,
            payment_method=request.form.get("payment_method", "Tiền mặt"),
            amount_received=request.form.get("amount_received"),
            discount_type=request.form.get("discount_type", "none"),
            discount_value=request.form.get("discount_value", 0),
            surcharge=request.form.get("surcharge", 0),
            cashier_id=cashier_id,
        )
        flash(
            f"Thanh toán thành công Hóa đơn #{result['invoice_id']} "
            f"(Tổng: {result['total_amount']:,.0f}đ · Tiền thừa: {result['change_amount']:,.0f}đ). "
            "Bàn đã được trả về trạng thái Trống.",
            "success",
        )
        return redirect(url_for("billing.receipt", invoice_id=result["invoice_id"]))
    except (KeyError, ValueError) as exc:
        flash(str(exc), "error")
        return redirect(url_for("billing.index"))


@billing_bp.route("/receipt/<int:invoice_id>", strict_slashes=False)
def receipt(invoice_id: int):
    """Hiển thị chi tiết hóa đơn đã thanh toán (hỗ trợ in trực tiếp)."""
    repo = _repo()
    try:
        invoice = repo.get_invoice(invoice_id)
    except KeyError as exc:
        flash(str(exc), "error")
        return redirect(url_for("billing.index"))

    return render_template("billing/receipt.html", invoice=invoice)
