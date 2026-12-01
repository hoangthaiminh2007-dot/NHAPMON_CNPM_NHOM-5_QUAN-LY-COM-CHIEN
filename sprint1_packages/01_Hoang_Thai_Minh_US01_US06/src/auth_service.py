"""Module xác thực và phân quyền nhân sự cho Quán Cơm Chiên (Sprint 1 — US-06)."""

from pathlib import Path
import sqlite3
from typing import Any, Optional, Union

from werkzeug.security import check_password_hash, generate_password_hash

from src.database import get_connection

ROLE_LABELS: dict[str, str] = {
    "ADMIN": "Chủ quán",
    "WAITER": "Phục vụ",
    "KITCHEN": "Nhân viên Bếp",
    "CASHIER": "Thu ngân",
}

# Quy định phân quyền truy cập từng phân hệ theo vai trò
ROLE_ROUTE_RULES: list[tuple[str, set[str]]] = [
    ("/menu", {"ADMIN"}),
    ("/reports", {"ADMIN"}),
    ("/orders", {"ADMIN", "WAITER"}),
    ("/kitchen", {"ADMIN", "KITCHEN", "WAITER"}),
    ("/billing", {"ADMIN", "CASHIER"}),
]

# 4 tài khoản demo mặc định (idempotent) phục vụ chạy thử & chấm bài
DEFAULT_USERS: list[tuple[str, str, str, str]] = [
    ("admin", "admin123", "Chủ quán Cơm Chiên", "ADMIN"),
    ("waiter", "waiter123", "Nhân viên Phục vụ", "WAITER"),
    ("kitchen", "kitchen123", "Đầu bếp Cơm Chiên", "KITCHEN"),
    ("cashier", "cashier123", "Nhân viên Thu ngân", "CASHIER"),
]


def can_access_path(role: str, path: str) -> bool:
    """Kiểm tra vai trò có quyền truy cập đường dẫn hay không."""
    for prefix, allowed_roles in ROLE_ROUTE_RULES:
        if path == prefix or path.startswith(prefix + "/"):
            return role in allowed_roles
    return True


def default_landing_path(role: str) -> str:
    """Trả về màn hình làm việc mặc định sau khi đăng nhập theo vai trò."""
    mapping = {
        "ADMIN": "/",
        "WAITER": "/orders",
        "KITCHEN": "/kitchen",
        "CASHIER": "/billing",
    }
    return mapping.get(role, "/")


class AuthRepository:
    """Quản lý tài khoản nhân sự trong bảng users (SQLite)."""

    def __init__(self, db_path: Union[str, Path]) -> None:
        self.db_path = db_path

    @staticmethod
    def _row_to_public_user(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "id": int(row["id"]),
            "username": row["username"],
            "full_name": row["full_name"],
            "role": row["role"],
            "role_label": ROLE_LABELS.get(row["role"], row["role"]),
            "created_at": row["created_at"],
        }

    def seed_default_users(self) -> None:
        """Khởi tạo 4 tài khoản mẫu nếu chưa có trong bảng users (idempotent)."""
        conn = get_connection(self.db_path)
        try:
            existing_rows = conn.execute("SELECT username FROM users;").fetchall()
            existing = {row["username"] for row in existing_rows}
            inserted = False
            for username, raw_password, full_name, role in DEFAULT_USERS:
                if username not in existing:
                    pw_hash = generate_password_hash(raw_password)
                    conn.execute(
                        """
                        INSERT INTO users (username, password_hash, full_name, role)
                        VALUES (?, ?, ?, ?);
                        """,
                        (username, pw_hash, full_name, role),
                    )
                    inserted = True
            if inserted:
                conn.commit()
        finally:
            conn.close()

    def create_user(
        self, username: str, password: str, full_name: str, role: str
    ) -> dict[str, Any]:
        """Tạo tài khoản nhân sự mới với mật khẩu đã băm."""
        clean_user = username.strip().lower() if isinstance(username, str) else ""
        clean_name = full_name.strip() if isinstance(full_name, str) else ""
        clean_role = role.strip().upper() if isinstance(role, str) else ""

        if not clean_user:
            raise ValueError("Tên đăng nhập không được để trống.")
        if not password or len(password) < 4:
            raise ValueError("Mật khẩu phải có ít nhất 4 ký tự.")
        if not clean_name:
            raise ValueError("Họ tên nhân sự không được để trống.")
        if clean_role not in ROLE_LABELS:
            raise ValueError(f"Vai trò '{role}' không hợp lệ.")

        pw_hash = generate_password_hash(password)
        conn = get_connection(self.db_path)
        try:
            cursor = conn.execute(
                """
                INSERT INTO users (username, password_hash, full_name, role)
                VALUES (?, ?, ?, ?);
                """,
                (clean_user, pw_hash, clean_name, clean_role),
            )
            conn.commit()
            user_id = cursor.lastrowid
            row = conn.execute(
                "SELECT id, username, full_name, role, created_at FROM users WHERE id = ?;",
                (user_id,),
            ).fetchone()
            return self._row_to_public_user(row)
        except sqlite3.IntegrityError as exc:
            raise ValueError(f"Tên đăng nhập '{clean_user}' đã tồn tại.") from exc
        finally:
            conn.close()

    def authenticate(self, username: str, password: str) -> Optional[dict[str, Any]]:
        """Xác thực tài khoản và mật khẩu; trả về thông tin người dùng nếu hợp lệ."""
        clean_user = username.strip().lower() if isinstance(username, str) else ""
        if not clean_user or not password:
            return None

        conn = get_connection(self.db_path)
        try:
            row = conn.execute(
                """
                SELECT id, username, password_hash, full_name, role, created_at
                FROM users
                WHERE LOWER(username) = ?;
                """,
                (clean_user,),
            ).fetchone()
            if row is None:
                return None
            if not check_password_hash(row["password_hash"], password):
                return None
            return self._row_to_public_user(row)
        finally:
            conn.close()

    def get_user_by_id(self, user_id: int) -> Optional[dict[str, Any]]:
        """Lấy thông tin người dùng theo ID."""
        conn = get_connection(self.db_path)
        try:
            row = conn.execute(
                "SELECT id, username, full_name, role, created_at FROM users WHERE id = ?;",
                (user_id,),
            ).fetchone()
            return self._row_to_public_user(row) if row is not None else None
        finally:
            conn.close()

    def list_users(self) -> list[dict[str, Any]]:
        """Lấy danh sách tài khoản (không gồm password_hash)."""
        conn = get_connection(self.db_path)
        try:
            rows = conn.execute(
                "SELECT id, username, full_name, role, created_at FROM users ORDER BY id ASC;"
            ).fetchall()
            return [self._row_to_public_user(row) for row in rows]
        finally:
            conn.close()
