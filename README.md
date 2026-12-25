# Hệ thống Quản lý và Đặt món Quán Cơm Chiên (Nhóm 5)

## Giới thiệu

- Nhóm: 5
- Đề tài: Hệ thống Quản lý và Đặt món Quán Cơm Chiên
- Mô tả: Phần mềm giúp các quán cơm chiên quy mô vừa và nhỏ số hóa quy trình vận hành thay cho ghi đơn giấy thủ công, giảm sai sót gọi món và rút ngắn thời gian phục vụ. Hệ thống phục vụ 4 vai trò nhân sự gồm Chủ quán (`ADMIN`), Phục vụ (`WAITER`), Nhân viên Bếp (`KITCHEN`) và Thu ngân (`CASHIER`) với cơ chế đăng nhập và phân quyền rõ ràng. Các chức năng chính bao gồm quản lý thực đơn, đặt món nhanh tại bàn, quản lý sơ đồ và chuyển bàn, màn hình bếp theo thứ tự FIFO, gọi thêm hoặc hủy món khi còn chờ chế biến, thanh toán kèm giảm giá/phụ thu và in hóa đơn, thống kê doanh thu ngày/tháng, tra cứu lịch sử hóa đơn và xuất báo cáo CSV chuẩn Excel.
- Công nghệ: Python 3.12+, Flask (`>=3.0,<4.0`), Jinja2 (HTML5/CSS3/JS), SQLite (`sqlite3`), `unittest` (AAA), Git/GitHub, Jira & Trello
- Link Jira: https://hoang-thai-minh.atlassian.net/jira/software/projects/SCRUM/summary

## Cài đặt và chạy

1. Yêu cầu: Python `3.12+` và Git (không cần cài hệ quản trị CSDL rời vì dùng SQLite tích hợp sẵn trong Python).
2. Cài thư viện: `pip install -r requirements.txt`
3. Tạo cơ sở dữ liệu: Không cần chạy script thủ công — khi khởi chạy `python app.py`, ứng dụng tự động tạo CSDL SQLite 6 bảng tại `instance/com_chien.db` từ `src/database/schema.sql`, đồng thời nạp sẵn 6 bàn ăn, 4 món mẫu và 4 tài khoản demo.
4. Chạy chương trình: `python app.py` (sau đó mở trình duyệt tại `http://127.0.0.1:5000/login`). Kiểm thử tự động: `python -m unittest discover -s tests -v` (**68/68 tests PASS**).
5. Tài khoản dùng thử:
   - Chủ quán (`ADMIN`): `admin` / `admin123`
   - Phục vụ (`WAITER`): `waiter` / `waiter123`
   - Nhân viên Bếp (`KITCHEN`): `kitchen` / `kitchen123`
   - Thu ngân (`CASHIER`): `cashier` / `cashier123`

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

## Thành viên

| Mã SV | Họ và tên | GitHub | Email commit | Vai trò |
|---|---|---|---|---|
| 25S1020067 | Hoàng Thái Minh | hoangthaiminh2007-dot | hoangthaiminh2007@gmail.com | Nhóm trưởng (Scrum Master) |
| 25S1020065 | Nguyễn Đình Mạnh | manhhk6782-wq | manhhk6782@gmail.com | Thành viên (Developer) |
| 25S1080009 | Lê Văn Chương | chuonglevan186-prog | chuonglevan186@gmail.com, chuonglevan186-prog | Thành viên (Developer) |
| 25S1020101 | Đào Hữu Thiện | tdaohuu4-glitch | tdaohuu4@gmail.com | Thành viên (Developer) |
| 25S1020055 | Đặng Tuấn Kiệt | dangkiet-web | kietdangtuanht@gmail.com | Thành viên (Developer) |

## Phân công và đóng góp

| Mã SV | Họ và tên | Nhiệm vụ chính | PR tiêu biểu | Đóng góp (%) |
|---|---|---|---|---|
| 25S1020067 | Hoàng Thái Minh | Khung ứng dụng Flask + SQLite, Thực đơn (US-01), Đăng nhập & RBAC 4 vai trò (US-06), Tích hợp E2E & tài liệu (S1-INT) | #6, #10, #15 | 100 |
| 25S1020065 | Nguyễn Đình Mạnh | Đặt món nhanh tại bàn (US-02), Quản lý sơ đồ & chuyển bàn ăn (US-07) | #20 | 80 |
| 25S1080009 | Lê Văn Chương | Màn hình bếp FIFO (US-03), Gọi thêm/hủy món trong đơn mở (US-08), Sơ đồ Use Case & Trạng thái bếp | #9, #14, #18 | 90 |
| 25S1020101 | Đào Hữu Thiện | Thanh toán & in hóa đơn (US-04), Giảm giá & phụ thu (US-09), Wireframe 5 màn hình chính | #7, #11, #12, #17 | 90 |
| 25S1020055 | Đặng Tuấn Kiệt | Dashboard báo cáo doanh thu & Top món (US-05), Tra cứu hóa đơn & xuất CSV (US-10), Thiết kế CSDL & ERD | #8, #13, #16 | 90 |

Ghi chú: PR #10 (commit `61c4607`) là phần core logic đặt món Chương 4 do 25S1020067 hỗ trợ làm thay cho 25S1020065; các nhánh Sprint 1 của 25S1020067 (US-01, US-06, S1-INT) được merge trực tiếp vào `main` tại các commit `0cd20c3`, `7410271`, `b8314ea`.

---

## Tài liệu Dự án (Sprint 0 & Sprint 1)
* 📋 **Product Backlog (10 User Stories - 47 SP):** [docs/PRODUCT_BACKLOG.md](docs/PRODUCT_BACKLOG.md)
* 🏗️ **Kiến trúc Hệ thống & CSDL (3-Layer + MVC):** [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
* 🗄️ **Thiết kế Cơ sở dữ liệu & Sơ đồ ERD (S0-03):** [docs/DATABASE.md](docs/DATABASE.md) | [docs/diagrams/erd.png](docs/diagrams/erd.png)
* 📊 **Sơ đồ Use Case & Trạng thái Bếp (S0-02):** [docs/diagrams/](docs/diagrams/)
* 🗓️ **Kế hoạch Sprint 0 & Sprint 1:** [docs/SPRINT_0_PLAN.md](docs/SPRINT_0_PLAN.md) | [docs/SPRINT_1_PLAN.md](docs/SPRINT_1_PLAN.md)
* 🎬 **Kịch bản Demo 4 Vai trò & Báo cáo:** [docs/DEMO_AND_REPORT_GUIDE.md](docs/DEMO_AND_REPORT_GUIDE.md)
* 🎨 **Wireframe 5 màn hình chính (S0-04):** [docs/wireframes/](docs/wireframes/)
* 🖼️ **Ảnh chụp Giao diện Thực tế (10 màn hình):** [docs/screenshots/](docs/screenshots/)
* 📌 **Jira Project:** https://hoang-thai-minh.atlassian.net/jira/software/projects/SCRUM/summary
* 📌 **Bảng quản lý công việc Trello:** https://trello.com/b/YFeM5jjH/nh%C3%B3m-5-h%E1%BB%87-th%E1%BB%91ng-qu%E1%BA%A3n-l%C3%BD-c%C6%A1m-chi%C3%AAn

---

## Tiến độ Core Logic (Thực hành Chương 4 — 5/5 Hoàn thành)

Mỗi phân hệ được phát triển trên **nhánh `feature/...` riêng từ `main`**, gồm code logic nghiệp vụ + **Unit Test theo cấu trúc AAA**, tạo **Pull Request** và **Merge vào `main`**:

| Issue | Nhiệm vụ (Technical Task) | Thành viên phụ trách | Nhánh Git | File Code & Unit Test | Trạng thái |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **#1** | Quản lý thực đơn món ăn (Menu Management) | `hoangthaiminh2007-dot` | `feature/menu-management` | `src/menu_service.py`<br>`tests/test_menu.py` | **Đã xong** (PR #6 merged, 5 tests PASS) |
| **#2** | Đặt món tại bàn cho khách hàng (Table Ordering) | `manhhk6782-wq` *(Minh làm thay)* | `feature/table-ordering` | `src/order_service.py`<br>`tests/test_order.py` | **Đã xong** (PR #10 merged, 6 tests PASS) |
| **#3** | Theo dõi trạng thái chế biến món tại bếp (Kitchen Display) | `chuonglevan186-prog` | `feature/kitchen-display` | `src/kitchen_service.py`<br>`tests/test_kitchen.py` | **Đã xong** (PR #9 merged, 4 tests PASS) |
| **#4** | Thanh toán và In/Xuất hóa đơn (Checkout & Billing) | `tdaohuu4-glitch` | `feature/checkout-billing` | `src/billing_service.py`<br>`tests/test_billing.py` | **Đã xong** (PR #7 merged, 4 tests PASS) |
| **#5** | Báo cáo và Thống kê doanh thu (Revenue Reporting) | `dangkiet-web` | `feature/revenue-reporting` | `src/report_service.py`<br>`tests/test_report.py` | **Đã xong** (PR #8 merged, 8 tests PASS) |

---

## Tiến độ Sprint 1 — Tích hợp Web App & SQLite (10/10 US + Tích hợp hoàn thành)

| Mã US | Tính năng Web App | Phụ trách | Nhánh Git | Trạng thái |
| :---: | :--- | :--- | :--- | :--- |
| **US-01** | Quản lý thực đơn món ăn (`/menu`) | `hoangthaiminh2007-dot` | `feature/sprint1-menu-web` | **Đã xong** (5 web tests PASS) |
| **US-02** | Đặt món nhanh tại bàn (`/orders`) | `manhhk6782-wq` | `feature/sprint1-order-web` | **Đã xong** (PR #20 merged, 4 web tests PASS) |
| **US-03** | Màn hình bếp theo dõi & đổi trạng thái (`/kitchen`) | `chuonglevan186-prog` | `feature/sprint1-kitchen-web` | **Đã xong** (PR #18 merged, 6 web tests PASS) |
| **US-04** | Thanh toán & xuất hóa đơn (`/billing`) | `tdaohuu4-glitch` | `feature/sprint1-billing-web` | **Đã xong** (PR #17 merged, 5 web tests PASS) |
| **US-05** | Dashboard báo cáo doanh thu & Top món (`/reports`) | `dangkiet-web` | `feature/sprint1-report-web` | **Đã xong** (PR #16 merged, 4 web tests PASS) |
| **US-06** | Đăng nhập & phân quyền 4 vai trò (`/login`) | `hoangthaiminh2007-dot` | `feature/sprint1-auth-roles` | **Đã xong** (5 web tests PASS) |
| **US-07** | Quản lý danh sách & sơ đồ bàn ăn | `manhhk6782-wq` | `feature/sprint1-order-web` | **Đã xong** (PR #20 merged, 4 web tests PASS) |
| **US-08** | Gọi thêm / hủy món trong đơn mở (`/kitchen/manage-orders`) | `chuonglevan186-prog` | `feature/sprint1-kitchen-web` | **Đã xong** (PR #18 merged, 3 web tests PASS) |
| **US-09** | Giảm giá (% / VND) & phụ thu khi thanh toán | `tdaohuu4-glitch` | `feature/sprint1-billing-web` | **Đã xong** (PR #17 merged) |
| **US-10** | Tra cứu lịch sử hóa đơn & xuất CSV UTF-8 BOM | `dangkiet-web` | `feature/sprint1-report-web` | **Đã xong** (PR #16 merged) |
| **S1-INT** | Tích hợp luồng End-to-End & tài liệu demo | `hoangthaiminh2007-dot` | `feature/sprint1-integration` | **Đã xong** (E2E test PASS) |

---

## Chi tiết Phân quyền 4 Vai trò

Hệ thống tự động khởi tạo 4 tài khoản mẫu (mật khẩu lưu dạng băm an toàn trong bảng `users`) để chạy thử và demo phân quyền:

| Vai trò | Tên đăng nhập | Mật khẩu | Quyền truy cập chính |
| :--- | :---: | :---: | :--- |
| **Chủ quán (`ADMIN`)** | `admin` | `admin123` | Toàn bộ hệ thống (`/menu`, `/orders`, `/kitchen`, `/billing`, `/reports`) |
| **Phục vụ (`WAITER`)** | `waiter` | `waiter123` | `/orders`, `/kitchen` (bị chặn `403` ở `/menu`, `/reports`, `/billing`) |
| **Nhân viên Bếp (`KITCHEN`)** | `kitchen` | `kitchen123` | `/kitchen` (bị chặn `403` ở `/menu`, `/reports`, `/billing`, `/orders`) |
| **Thu ngân (`CASHIER`)** | `cashier` | `cashier123` | `/billing` (bị chặn `403` ở `/menu`, `/reports`, `/kitchen`, `/orders`) |

> **Lưu ý phân quyền `US-10`:** Để bảo mật số liệu doanh thu tổng thể của quán, toàn bộ cụm `/reports` (Dashboard KPI, tra cứu toàn bộ hóa đơn, xuất CSV) chỉ cấp quyền cho `ADMIN`; vai trò `CASHIER` xem hóa đơn gần đây và in lại hóa đơn trực tiếp tại `/billing` và `/billing/receipt/<id>`.

---

## Ảnh chụp Giao diện Web App Thực tế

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
