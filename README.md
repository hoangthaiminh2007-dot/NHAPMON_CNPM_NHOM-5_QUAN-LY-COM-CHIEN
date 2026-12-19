# Hệ thống Quản lý và Đặt món Quán Cơm Chiên (Nhóm 5)
---

## 1. Tầm nhìn sản phẩm (Product Vision)
Hệ thống hỗ trợ quản lý thực đơn, đặt món nhanh tại bàn, theo dõi tình trạng đơn và thống kê doanh thu hiệu quả cho quán cơm chiên.

Phần mềm hướng tới việc tối ưu hóa quy trình vận hành cho các quán cơm chiên quy mô vừa và nhỏ, giảm thiểu sai sót trong quá trình gọi món thủ công, tăng tốc độ phục vụ tại bàn và cung cấp hệ thống báo cáo doanh thu trực quan, minh bạch cho chủ quán.

---

## 2. Công nghệ & Công cụ sử dụng (Tech Stack)
* **Ngôn ngữ lập trình:** Python (`3.12+`)
* **Web Framework:** Flask (`>=3.0,<4.0`) + Jinja2 (HTML5/CSS3/JS)
* **Cơ sở dữ liệu:** SQLite (`sqlite3`)
* **Testing Framework:** `unittest` (thư viện chuẩn Python, cấu trúc AAA: Arrange - Act - Assert)
* **Quản lý dự án & Mã nguồn:** Git, GitHub, [Trello Board Nhóm 5](https://trello.com/b/YFeM5jjH/nh%C3%B3m-5-h%E1%BB%87-th%E1%BB%91ng-qu%E1%BA%A3n-l%C3%BD-c%C6%A1m-chi%C3%AAn)

---

## 3. Tài liệu Dự án (Sprint 0 & Sprint 1)
* 📋 **Product Backlog (10 User Stories - 47 SP):** [docs/PRODUCT_BACKLOG.md](docs/PRODUCT_BACKLOG.md)
* 🏗️ **Kiến trúc Hệ thống & CSDL (3-Layer + MVC):** [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
* 🗄️ **Thiết kế Cơ sở dữ liệu & Sơ đồ ERD (S0-03):** [docs/DATABASE.md](docs/DATABASE.md) | [docs/diagrams/erd.png](docs/diagrams/erd.png)
* 📊 **Sơ đồ Use Case & Trạng thái Bếp (S0-02):** [docs/diagrams/](docs/diagrams/)
* 🗓️ **Kế hoạch Sprint 0 & Sprint 1:** [docs/SPRINT_0_PLAN.md](docs/SPRINT_0_PLAN.md) | [docs/SPRINT_1_PLAN.md](docs/SPRINT_1_PLAN.md)
* 🎬 **Kịch bản Demo 4 Vai trò & Báo cáo:** [docs/DEMO_AND_REPORT_GUIDE.md](docs/DEMO_AND_REPORT_GUIDE.md)
* 🎨 **Wireframe 5 màn hình chính (S0-04):** [docs/wireframes/](docs/wireframes/)
* 🖼️ **Ảnh chụp Giao diện Thực tế (10 màn hình):** [docs/screenshots/](docs/screenshots/)
* 📌 **Bảng quản lý công việc Trello:** https://trello.com/b/YFeM5jjH/nh%C3%B3m-5-h%E1%BB%87-th%E1%BB%91ng-qu%E1%BA%A3n-l%C3%BD-c%C6%A1m-chi%C3%AAn

---

## 4. Danh sách thành viên nhóm (5 thành viên)

| STT | Họ và tên | MSSV | Vai trò trong Scrum | Tài khoản GitHub |
| :---: | :--- | :---: | :--- | :--- |
| 1 | Hoàng Thái Minh | 25S1020067 | **Scrum Master** | [@hoangthaiminh2007-dot](https://github.com/hoangthaiminh2007-dot) |
| 2 | Nguyễn Đình Mạnh | 25S1020065 | Developer | [@manhhk6782-wq](https://github.com/manhhk6782-wq) |
| 3 | Lê Văn Chương | 25S1080009 | Developer | [@chuonglevan186-prog](https://github.com/chuonglevan186-prog) |
| 4 | Đào Hữu Thiện | 25S1020101 | Developer | [@tdaohuu4-glitch](https://github.com/tdaohuu4-glitch) |
| 5 | Đặng Tuấn Kiệt | 25S1020055 | Developer | [@dangkiet-web](https://github.com/dangkiet-web) |

---

## 5. Tiến độ Core Logic (Thực hành Chương 4 — 5/5 Hoàn thành)

Mỗi phân hệ được phát triển trên **nhánh `feature/...` riêng từ `main`**, gồm code logic nghiệp vụ + **Unit Test theo cấu trúc AAA**, tạo **Pull Request** và **Merge vào `main`**:

| Issue | Nhiệm vụ (Technical Task) | Thành viên phụ trách | Nhánh Git | File Code & Unit Test | Trạng thái |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **#1** | Quản lý thực đơn món ăn (Menu Management) | `@hoangthaiminh2007-dot` | `feature/menu-management` | `src/menu_service.py`<br>`tests/test_menu.py` | **Đã xong** (PR #6 merged, 5 tests PASS) |
| **#2** | Đặt món tại bàn cho khách hàng (Table Ordering) | `@manhhk6782-wq` *(Minh làm thay)* | `feature/table-ordering` | `src/order_service.py`<br>`tests/test_order.py` | **Đã xong** (PR #10 merged, 6 tests PASS) |
| **#3** | Theo dõi trạng thái chế biến món tại bếp (Kitchen Display) | `@chuonglevan186-prog` | `feature/kitchen-display` | `src/kitchen_service.py`<br>`tests/test_kitchen.py` | **Đã xong** (PR #9 merged, 4 tests PASS) |
| **#4** | Thanh toán và In/Xuất hóa đơn (Checkout & Billing) | `@tdaohuu4-glitch` | `feature/checkout-billing` | `src/billing_service.py`<br>`tests/test_billing.py` | **Đã xong** (PR #7 merged, 4 tests PASS) |
| **#5** | Báo cáo và Thống kê doanh thu (Revenue Reporting) | `@dangkiet-web` | `feature/revenue-reporting` | `src/report_service.py`<br>`tests/test_report.py` | **Đã xong** (PR #8 merged, 8 tests PASS) |

---

## 6. Tiến độ Sprint 1 — Tích hợp Web App & SQLite (10/10 US + Tích hợp hoàn thành)

| Mã US | Tính năng Web App | Phụ trách | Nhánh Git | Trạng thái |
| :---: | :--- | :--- | :--- | :--- |
| **US-01** | Quản lý thực đơn món ăn (`/menu`) | `@hoangthaiminh2007-dot` | `feature/sprint1-menu-web` | **Đã xong** (5 web tests PASS) |
| **US-02** | Đặt món nhanh tại bàn (`/orders`) | `@manhhk6782-wq` | `feature/sprint1-order-web` | **Đã xong** (PR #20 merged, 4 web tests PASS) |
| **US-03** | Màn hình bếp theo dõi & đổi trạng thái (`/kitchen`) | `@chuonglevan186-prog` | `feature/sprint1-kitchen-web` | **Đã xong** (PR #18 merged, 6 web tests PASS) |
| **US-04** | Thanh toán & xuất hóa đơn (`/billing`) | `@tdaohuu4-glitch` | `feature/sprint1-billing-web` | **Đã xong** (PR #17 merged, 5 web tests PASS) |
| **US-05** | Dashboard báo cáo doanh thu & Top món (`/reports`) | `@dangkiet-web` | `feature/sprint1-report-web` | **Đã xong** (PR #16 merged, 4 web tests PASS) |
| **US-06** | Đăng nhập & phân quyền 4 vai trò (`/login`) | `@hoangthaiminh2007-dot` | `feature/sprint1-auth-roles` | **Đã xong** (5 web tests PASS) |
| **US-07** | Quản lý danh sách & sơ đồ bàn ăn | `@manhhk6782-wq` | `feature/sprint1-order-web` | **Đã xong** (PR #20 merged, 4 web tests PASS) |
| **US-08** | Gọi thêm / hủy món trong đơn mở (`/kitchen/manage-orders`) | `@chuonglevan186-prog` | `feature/sprint1-kitchen-web` | **Đã xong** (PR #18 merged, 3 web tests PASS) |
| **US-09** | Giảm giá (% / VND) & phụ thu khi thanh toán | `@tdaohuu4-glitch` | `feature/sprint1-billing-web` | **Đã xong** (PR #17 merged) |
| **US-10** | Tra cứu lịch sử hóa đơn & xuất CSV UTF-8 BOM | `@dangkiet-web` | `feature/sprint1-report-web` | **Đã xong** (PR #16 merged) |
| **S1-INT** | Tích hợp luồng End-to-End & tài liệu demo | `@hoangthaiminh2007-dot` | `feature/sprint1-integration` | **Đã xong** (E2E test PASS) |

---

## 7. Tài khoản Demo 4 Vai trò (`python app.py`)

Hệ thống tự động khởi tạo 4 tài khoản mẫu (mật khẩu lưu dạng băm an toàn trong bảng `users`) để chạy thử và demo phân quyền:

| Vai trò | Tên đăng nhập | Mật khẩu | Quyền truy cập chính |
| :--- | :---: | :---: | :--- |
| **Chủ quán (`ADMIN`)** | `admin` | `admin123` | Toàn bộ hệ thống (`/menu`, `/orders`, `/kitchen`, `/billing`, `/reports`) |
| **Phục vụ (`WAITER`)** | `waiter` | `waiter123` | `/orders`, `/kitchen` (bị chặn `403` ở `/menu`, `/reports`, `/billing`) |
| **Nhân viên Bếp (`KITCHEN`)** | `kitchen` | `kitchen123` | `/kitchen` (bị chặn `403` ở `/menu`, `/reports`, `/billing`, `/orders`) |
| **Thu ngân (`CASHIER`)** | `cashier` | `cashier123` | `/billing` (bị chặn `403` ở `/menu`, `/reports`, `/kitchen`, `/orders`) |

> **Lưu ý phân quyền `US-10`:** Để bảo mật số liệu doanh thu tổng thể của quán, toàn bộ cụm `/reports` (Dashboard KPI, tra cứu toàn bộ hóa đơn, xuất CSV) chỉ cấp quyền cho `ADMIN`; vai trò `CASHIER` xem hóa đơn gần đây và in lại hóa đơn trực tiếp tại `/billing` và `/billing/receipt/<id>`.

---

## 8. Hướng dẫn Clone, Cài đặt Môi trường, Chạy Web App & Unit Test

```bash
# 1. Clone repository về máy (hoặc git pull origin main nếu đã clone)
git clone https://github.com/hoangthaiminh2007-dot/NHAPMON_CNPM_NHOM-5_QUAN-LY-COM-CHIEN.git
cd NHAPMON_CNPM_NHOM-5_QUAN-LY-COM-CHIEN

# 2. Cài đặt thư viện
pip install -r requirements.txt

# 3. Chạy toàn bộ Unit Test & Integration Test (68 tests PASS)
python -m unittest discover -s tests -v

# 4. Khởi chạy ứng dụng Web Flask (tự tạo CSDL SQLite 6 bảng tại instance/com_chien.db)
python app.py
# Sau đó mở trình duyệt tại: http://127.0.0.1:5000/login
```

---

## 9. Ảnh chụp Giao diện Web App Thực tế

| Đăng nhập 4 vai trò (`/login`) | Quản lý Thực đơn (`/menu`) |
| :---: | :---: |
| ![Đăng nhập](docs/screenshots/01_login.png) | ![Thực đơn](docs/screenshots/02_menu.png) |

| Đặt món tại bàn (`/orders`) | Sơ đồ & Chuyển bàn (`/orders/tables`) |
| :---: | :---: |
| ![Đặt món](docs/screenshots/03_orders.png) | ![Sơ đồ bàn](docs/screenshots/04_tables.png) |

| Màn hình Bếp FIFO (`/kitchen`) | Gọi thêm / Hủy món (`/kitchen/manage-orders`) |
| :---: | :---: |
| ![Màn hình bếp](docs/screenshots/05_kitchen.png) | ![Sửa đơn](docs/screenshots/06_modify_order.png) |

| Thanh toán & Giảm giá (`/billing`) | Hóa đơn in (`/billing/receipt/1`) |
| :---: | :---: |
| ![Thanh toán](docs/screenshots/07_billing.png) | ![Hóa đơn](docs/screenshots/08_receipt.png) |

| Báo cáo Doanh thu (`/reports`) | Tra cứu Lịch sử Hóa đơn (`/reports/invoices`) |
| :---: | :---: |
| ![Báo cáo](docs/screenshots/09_reports.png) | ![Lịch sử hóa đơn](docs/screenshots/10_invoices.png) |
