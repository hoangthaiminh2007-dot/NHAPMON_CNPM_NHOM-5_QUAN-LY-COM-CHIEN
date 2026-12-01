"""Unit & Integration Test cho Đăng nhập & Phân quyền 4 vai trò (US-06) theo AAA."""

import gc
from pathlib import Path
import tempfile
import unittest

from app import create_app
from src.auth_service import AuthRepository


class TestAuthWeb(unittest.TestCase):
    """Kiểm thử băm mật khẩu, đăng nhập, đăng xuất và phân quyền theo vai trò."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self._tmp.name) / "test_auth.db")
        self.app = create_app(
            {"TESTING": True, "AUTH_REQUIRED": True, "DATABASE_PATH": self.db_path}
        )
        self.client = self.app.test_client()
        self.repo = AuthRepository(self.db_path)

    def tearDown(self) -> None:
        gc.collect()
        self._tmp.cleanup()

    def test_seed_default_users_stores_hashed_passwords(self) -> None:
        # 1. Arrange & 2. Act
        self.repo.seed_default_users()
        users = self.repo.list_users()
        auth_ok = self.repo.authenticate("admin", "admin123")
        auth_bad = self.repo.authenticate("admin", "wrongpass")

        # 3. Assert
        self.assertEqual(len(users), 4)
        self.assertIsNotNone(auth_ok)
        self.assertEqual(auth_ok["role"], "ADMIN")
        self.assertIsNone(auth_bad)

    def test_unauthenticated_user_redirected_to_login(self) -> None:
        # 1. Arrange & 2. Act
        response = self.client.get("/menu")

        # 3. Assert
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.headers["Location"])

    def test_login_invalid_credentials_returns_401(self) -> None:
        # 1. Arrange & 2. Act
        response = self.client.post(
            "/login", data={"username": "admin", "password": "sai"}
        )

        # 3. Assert
        self.assertEqual(response.status_code, 401)
        self.assertIn("Sai tên đăng nhập hoặc mật khẩu", response.get_data(as_text=True))

    def test_waiter_role_allowed_orders_but_forbidden_reports_and_menu(self) -> None:
        # 1. Arrange
        login_res = self.client.post(
            "/login",
            data={"username": "waiter", "password": "waiter123"},
            follow_redirects=False,
        )
        self.assertEqual(login_res.status_code, 302)

        # 2. Act
        orders_res = self.client.get("/orders")
        menu_res = self.client.get("/menu")
        reports_res = self.client.get("/reports")

        # 3. Assert
        self.assertEqual(orders_res.status_code, 200)
        self.assertEqual(menu_res.status_code, 403)
        self.assertEqual(reports_res.status_code, 403)

    def test_admin_can_access_all_and_logout_clears_session(self) -> None:
        # 1. Arrange
        self.client.post("/login", data={"username": "admin", "password": "admin123"})

        # 2. Act
        menu_res = self.client.get("/menu")
        logout_res = self.client.post("/logout", follow_redirects=False)
        after_logout = self.client.get("/menu")

        # 3. Assert
        self.assertEqual(menu_res.status_code, 200)
        self.assertEqual(logout_res.status_code, 302)
        self.assertEqual(after_logout.status_code, 302)


if __name__ == "__main__":
    unittest.main()
