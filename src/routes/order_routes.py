"""Blueprint Đặt món tại bàn (US-02) & Quản lý bàn ăn (US-07) — Nguyễn Đình Mạnh."""

from flask import Blueprint, current_app, flash, g, redirect, render_template, request, url_for

from src.order_service import OrderRepository, TABLE_AVAILABLE, VALID_TABLE_STATUSES

order_bp = Blueprint("orders", __name__, url_prefix="/orders")


def _repo() -> OrderRepository:
    return OrderRepository(current_app.config["DATABASE_PATH"])


@order_bp.route("", strict_slashes=False)
@order_bp.route("/", strict_slashes=False)
def index():
    """Màn hình đặt món nhanh tại bàn cho nhân viên phục vụ (US-02)."""
    repo = _repo()
    tables = repo.list_tables()
    free_tables = [t for t in tables if t["status"] == TABLE_AVAILABLE]
    menu_items = repo.list_menu_items(only_available=False)
    open_orders = repo.list_open_orders_summary()

    return render_template(
        "orders/index.html",
        tables=tables,
        free_tables=free_tables,
        menu_items=menu_items,
        open_orders=open_orders,
    )


@order_bp.route("/submit", methods=["POST"])
def submit_order():
    """Nhận danh sách món khách gọi, tạo đơn và gửi ngay xuống bếp."""
    repo = _repo()
    table_id = request.form.get("table_id", "").strip()

    selected_items: list[dict[str, object]] = []
    # Hỗ trợ nhập qua bảng thực đơn (qty_<item_id> & note_<item_id>)
    for key, raw_qty in request.form.items():
        if key.startswith("qty_"):
            item_id = key[4:]
            raw_clean = raw_qty.strip()
            if not raw_clean or raw_clean == "0":
                continue
            note = request.form.get(f"note_{item_id}", "").strip()
            selected_items.append(
                {
                    "menu_item_id": item_id,
                    "quantity": raw_clean,
                    "note": note,
                }
            )

    current_user = getattr(g, "current_user", None)
    waiter_id = current_user["id"] if isinstance(current_user, dict) else None

    try:
        result = repo.create_and_submit_order(
            table_id=table_id,
            items=selected_items,
            waiter_id=waiter_id,
        )
        flash(
            f"Đã gửi đơn #{result['order_id']} cho Bàn {result['table_number']} "
            f"({result['item_count']} món — tạm tính {result['subtotal']:,.0f}đ) xuống bếp.",
            "success",
        )
    except ValueError as exc:
        flash(str(exc), "error")

    return redirect(url_for("orders.index"))


@order_bp.route("/tables", strict_slashes=False)
def manage_tables():
    """Màn hình quản lý danh sách bàn ăn, sơ đồ trạng thái và chuyển bàn (US-07)."""
    repo = _repo()
    tables = repo.list_tables()
    busy_tables = [t for t in tables if t["open_order_id"] is not None]
    free_tables = [t for t in tables if t["status"] == TABLE_AVAILABLE]
    edit_id = request.args.get("edit", type=int)
    edit_table = next((t for t in tables if t["id"] == edit_id), None) if edit_id is not None else None
    return render_template(
        "orders/tables.html",
        tables=tables,
        busy_tables=busy_tables,
        free_tables=free_tables,
        valid_statuses=VALID_TABLE_STATUSES,
        edit_table=edit_table,
    )


@order_bp.route("/tables/add", methods=["POST"])
def add_table():
    """Thêm bàn ăn mới."""
    repo = _repo()
    try:
        created = repo.add_table(
            table_number=request.form.get("table_number"),
            capacity=request.form.get("capacity", 4),
        )
        flash(
            f"Đã thêm Bàn {created['table_number']} ({created['capacity']} ghế).",
            "success",
        )
    except ValueError as exc:
        flash(str(exc), "error")
    return redirect(url_for("orders.manage_tables"))


@order_bp.route("/tables/<int:table_id>/edit", methods=["POST"])
def edit_table(table_id: int):
    """Cập nhật số bàn, sức chứa hoặc trạng thái bàn."""
    repo = _repo()
    try:
        repo.update_table(
            table_id=table_id,
            table_number=request.form.get("table_number"),
            capacity=request.form.get("capacity"),
            status=request.form.get("status"),
        )
        flash("Đã cập nhật thông tin bàn ăn.", "success")
    except (KeyError, ValueError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("orders.manage_tables"))


@order_bp.route("/tables/<int:table_id>/delete", methods=["POST"])
def delete_table(table_id: int):
    """Xóa bàn trống khỏi hệ thống."""
    repo = _repo()
    try:
        num = repo.delete_table(table_id)
        flash(f"Đã xóa Bàn {num}.", "success")
    except (KeyError, ValueError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("orders.manage_tables"))


@order_bp.route("/tables/transfer", methods=["POST"])
def transfer_table():
    """Chuyển đơn hàng đang mở sang một bàn trống khác."""
    repo = _repo()
    try:
        res = repo.transfer_table(
            from_table_id=request.form.get("from_table_id"),
            to_table_id=request.form.get("to_table_id"),
        )
        flash(
            f"Đã chuyển đơn #{res['order_id']} từ Bàn {res['from_table']} sang Bàn {res['to_table']}.",
            "success",
        )
    except ValueError as exc:
        flash(str(exc), "error")
    return redirect(url_for("orders.manage_tables"))
