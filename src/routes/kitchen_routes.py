"""Blueprint Màn hình Bếp (US-03) & Gọi thêm/Hủy món (US-08) — Lê Văn Chương."""

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from src.kitchen_service import ALL_KITCHEN_STATUSES, KitchenRepository

kitchen_bp = Blueprint("kitchen", __name__, url_prefix="/kitchen")


def _repo() -> KitchenRepository:
    return KitchenRepository(current_app.config["DATABASE_PATH"])


@kitchen_bp.route("", strict_slashes=False)
@kitchen_bp.route("/", strict_slashes=False)
def index():
    """Hiển thị danh sách phiếu món FIFO tại bếp và cho phép đổi trạng thái 1 chiều."""
    repo = _repo()
    status_filter = request.args.get("status", "").strip()
    tickets = repo.list_tickets(status_filter=status_filter or None)
    counts = repo.get_status_counts()

    return render_template(
        "kitchen/index.html",
        tickets=tickets,
        counts=counts,
        status_filter=status_filter,
        all_statuses=ALL_KITCHEN_STATUSES,
    )


@kitchen_bp.route("/items/<int:item_id>/status", methods=["POST"])
def update_status(item_id: int):
    """Cập nhật trạng thái phiếu món (Chờ chế biến -> Đang chế biến -> Hoàn thành)."""
    repo = _repo()
    new_status = request.form.get("new_status", "").strip()
    try:
        res = repo.update_ticket_status(item_id, new_status)
        flash(
            f"Phiếu #{res['id']} ({res['dish_name']}): '{res['old_status']}' → '{res['new_status']}'.",
            "success",
        )
    except (KeyError, ValueError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("kitchen.index"))


@kitchen_bp.route("/manage-orders", strict_slashes=False)
def manage_orders():
    """Màn hình US-08: Gọi thêm món hoặc hủy món (còn Chờ chế biến) trong đơn đang mở."""
    repo = _repo()
    open_orders = repo.list_open_orders_for_modify()
    menu_items = repo.list_available_menu_items()
    return render_template(
        "kitchen/modify_order.html",
        open_orders=open_orders,
        menu_items=menu_items,
    )


@kitchen_bp.route("/orders/<int:order_id>/add-item", methods=["POST"])
def add_item_to_order(order_id: int):
    """Gọi bổ sung món vào đơn đang OPEN và gửi ngay xuống bếp."""
    repo = _repo()
    try:
        res = repo.add_item_to_open_order(
            order_id=order_id,
            menu_item_id=request.form.get("menu_item_id", ""),
            quantity=request.form.get("quantity", 1),
            note=request.form.get("note", ""),
        )
        flash(
            f"Đã gọi thêm {res['quantity']} × '{res['dish_name']}' vào Đơn #{res['order_id']} (Chờ chế biến).",
            "success",
        )
    except ValueError as exc:
        flash(str(exc), "error")
    return redirect(url_for("kitchen.manage_orders"))


@kitchen_bp.route("/items/<int:item_id>/cancel", methods=["POST"])
def cancel_item(item_id: int):
    """Hủy món đang ở trạng thái Chờ chế biến; chặn hủy nếu bếp đã nấu/hoàn thành."""
    repo = _repo()
    try:
        res = repo.cancel_order_item(item_id)
        flash(
            f"Đã hủy '{res['dish_name']}' khỏi Đơn #{res['order_id']}. "
            f"Tạm tính mới: {res['new_subtotal']:,.0f}đ.",
            "success",
        )
    except (KeyError, ValueError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("kitchen.manage_orders"))
