"""Blueprint Đăng nhập & Phân quyền tài khoản nhân sự (Sprint 1 — US-06 — Hoàng Thái Minh)."""

from flask import (
    Blueprint,
    current_app,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from src.auth_service import (
    AuthRepository,
    DEFAULT_USERS,
    ROLE_LABELS,
    can_access_path,
    default_landing_path,
)

auth_bp = Blueprint("auth", __name__)

PUBLIC_PREFIXES = ("/login", "/logout", "/health", "/static")


def _repo() -> AuthRepository:
    return AuthRepository(current_app.config["DATABASE_PATH"])


def _is_auth_required() -> bool:
    """Mặc định bật phân quyền khi chạy app thật; khi TESTING chỉ bật nếu AUTH_REQUIRED=True."""
    explicit = current_app.config.get("AUTH_REQUIRED")
    if explicit is not None:
        return bool(explicit)
    return not bool(current_app.config.get("TESTING", False))


@auth_bp.before_app_request
def load_user_and_enforce_rbac():
    """Tự động nạp tài khoản mẫu, đọc session và kiểm tra phân quyền truy cập."""
    repo = _repo()
    repo.seed_default_users()

    g.current_user = None
    user_id = session.get("user_id")
    if user_id is not None:
        user = repo.get_user_by_id(int(user_id))
        if user is not None:
            g.current_user = user
        else:
            session.pop("user_id", None)

    if not _is_auth_required():
        return None

    path = request.path
    if path == "/" or any(path == p or path.startswith(p + "/") for p in PUBLIC_PREFIXES):
        return None

    if g.current_user is None:
        flash("Vui lòng đăng nhập để sử dụng chức năng này.", "error")
        return redirect(url_for("auth.login", next=path))

    if not can_access_path(g.current_user["role"], path):
        return (
            render_template(
                "auth/forbidden.html",
                requested_path=path,
                current_user=g.current_user,
            ),
            403,
        )
    return None


@auth_bp.app_context_processor
def inject_auth_context():
    """Đưa biến current_user và danh sách nhãn vai trò vào mọi template."""
    return {
        "current_user": getattr(g, "current_user", None),
        "role_labels": ROLE_LABELS,
    }


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Trang đăng nhập cho 4 vai trò nhân sự."""
    next_url = request.args.get("next") or request.form.get("next") or ""
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        user = _repo().authenticate(username, password)
        if user is None:
            flash("Sai tên đăng nhập hoặc mật khẩu. Vui lòng thử lại.", "error")
            return (
                render_template(
                    "auth/login.html",
                    username=username,
                    next_url=next_url,
                    demo_accounts=DEFAULT_USERS,
                ),
                401,
            )

        session.clear()
        session["user_id"] = user["id"]
        flash(f"Đăng nhập thành công — Xin chào {user['full_name']} ({user['role_label']}).", "success")

        if next_url.startswith("/") and not next_url.startswith("//") and can_access_path(user["role"], next_url):
            return redirect(next_url)
        return redirect(default_landing_path(user["role"]))

    return render_template(
        "auth/login.html",
        username="",
        next_url=next_url,
        demo_accounts=DEFAULT_USERS,
    )


@auth_bp.route("/logout", methods=["POST", "GET"])
def logout():
    """Đăng xuất khỏi phiên hiện tại."""
    session.clear()
    flash("Đã đăng xuất khỏi hệ thống.", "success")
    return redirect(url_for("auth.login"))
