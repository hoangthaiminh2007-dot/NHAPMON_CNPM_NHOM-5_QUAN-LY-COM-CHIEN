"""Blueprint phân hệ Quản lý Thực đơn (Sprint 1 — US-01 — Hoàng Thái Minh)."""

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from src.menu_service import MenuRepository

menu_bp = Blueprint("menu", __name__, url_prefix="/menu")


def _repo() -> MenuRepository:
    return MenuRepository(current_app.config["DATABASE_PATH"])


@menu_bp.route("", strict_slashes=False)
@menu_bp.route("/", strict_slashes=False)
def index():
    """Hiển thị danh sách món ăn, bộ lọc và form thêm/sửa món."""
    repo = _repo()
    selected_category = request.args.get("category", "").strip()
    selected_status = request.args.get("status", "").strip()
    keyword = request.args.get("q", "").strip()
    edit_id = request.args.get("edit", "").strip()

    items = repo.list_items(
        category=selected_category or None,
        status=selected_status or None,
        keyword=keyword or None,
    )
    categories = repo.list_categories()

    edit_item = None
    if edit_id:
        try:
            edit_item = repo.get_item(edit_id)
        except KeyError:
            flash(f"Không tìm thấy món có mã '{edit_id}'.", "error")

    all_items = repo.list_items()
    available_count = sum(1 for item in all_items if item.available)

    return render_template(
        "menu/index.html",
        items=items,
        categories=categories,
        selected_category=selected_category,
        selected_status=selected_status,
        keyword=keyword,
        edit_item=edit_item,
        total_count=len(all_items),
        available_count=available_count,
        unavailable_count=len(all_items) - available_count,
    )


@menu_bp.route("/add", methods=["POST"])
def add_item():
    """Thêm món mới vào bảng menu_items."""
    repo = _repo()
    item_id = request.form.get("item_id", "")
    name = request.form.get("name", "")
    price = request.form.get("price", "")
    category = request.form.get("category", "")
    image_url = request.form.get("image_url", "")
    available = request.form.get("available") == "1"

    try:
        created = repo.add_item(
            item_id=item_id,
            name=name,
            price=price,
            category=category,
            image_url=image_url,
            available=available,
        )
        flash(f"Đã thêm món '{created.name}' ({created.item_id}) vào thực đơn.", "success")
    except ValueError as exc:
        flash(str(exc), "error")

    return redirect(url_for("menu.index"))


@menu_bp.route("/<item_id>/edit", methods=["POST"])
def edit_item(item_id: str):
    """Cập nhật thông tin món ăn đang có."""
    repo = _repo()
    name = request.form.get("name", "")
    price = request.form.get("price", "")
    category = request.form.get("category", "")
    image_url = request.form.get("image_url", "")
    available = request.form.get("available") == "1"

    try:
        updated = repo.update_item(
            item_id=item_id,
            name=name,
            price=price,
            category=category,
            image_url=image_url,
            available=available,
        )
        flash(f"Đã cập nhật món '{updated.name}' ({updated.item_id}).", "success")
    except (KeyError, ValueError) as exc:
        flash(str(exc), "error")

    return redirect(url_for("menu.index"))


@menu_bp.route("/<item_id>/toggle", methods=["POST"])
def toggle_item(item_id: str):
    """Đảo nhanh trạng thái Còn món <-> Hết món."""
    repo = _repo()
    try:
        updated = repo.toggle_availability(item_id)
        label = "Còn món" if updated.available else "Hết món"
        flash(f"Đã chuyển '{updated.name}' sang trạng thái {label}.", "success")
    except KeyError as exc:
        flash(str(exc), "error")

    return redirect(url_for("menu.index"))


@menu_bp.route("/<item_id>/delete", methods=["POST"])
def delete_item(item_id: str):
    """Xóa món ăn khỏi thực đơn."""
    repo = _repo()
    try:
        deleted = repo.delete_item(item_id)
        flash(f"Đã xóa món '{deleted.name}' khỏi thực đơn.", "success")
    except (KeyError, ValueError) as exc:
        flash(str(exc), "error")

    return redirect(url_for("menu.index"))
