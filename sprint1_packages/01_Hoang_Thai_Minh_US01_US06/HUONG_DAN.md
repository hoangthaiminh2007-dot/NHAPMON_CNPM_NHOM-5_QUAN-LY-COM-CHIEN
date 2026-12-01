# Hướng dẫn Sprint 1 — Hoàng Thái Minh (`@hoangthaiminh2007-dot`)

- **Phạm vi:**
  - **Chặng 1 (`US-01` — 5 SP):** Quản lý thực đơn (`/menu`: CRUD, lọc danh mục/trạng thái, bật/tắt còn/hết món nối SQLite).
  - **Chặng 2 (`US-06` — 5 SP):** Đăng nhập & phân quyền 4 vai trò (`ADMIN`, `WAITER`, `KITCHEN`, `CASHIER`) + giao diện nền dùng chung (`base.html`, `style.css`).
- **Tài khoản demo tự tạo sẵn:** `admin/admin123`, `waiter/waiter123`, `kitchen/kitchen123`, `cashier/cashier123`.

## Các bước thực hiện
1. Đứng tại thư mục gốc repo, kéo bản mới nhất và tạo nhánh riêng:
   ```bash
   git checkout main
   git pull origin main
   git checkout -b feature/sprint1-menu-web
   ```
2. Copy toàn bộ thư mục `src/`, `templates/`, `static/`, `tests/` từ `sprint1_packages/01_Hoang_Thai_Minh_US01_US06/` đè vào thư mục gốc repo *(có thể tách riêng 2 PR: PR 1 chỉ copy phần `US-01`, PR 2 copy thêm `auth_service.py`, `auth_routes.py`, `routes/__init__.py`, `templates/auth/`, `test_auth_web.py` cho `US-06`)*.
3. Chạy kiểm thử toàn bộ dự án:
   ```bash
   python -m unittest discover -s tests -v
   ```
4. Chạy thử Web App (`python app.py`), đăng nhập bằng `admin/admin123` tại `http://127.0.0.1:5000/login` và kiểm tra `/menu`.
5. Commit, push nhánh và mở PR nhờ Đào Hữu Thiện hoặc Lê Văn Chương review.
