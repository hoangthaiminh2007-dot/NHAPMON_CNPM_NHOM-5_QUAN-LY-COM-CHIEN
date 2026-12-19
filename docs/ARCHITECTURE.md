# Kiến trúc Hệ thống Phần mềm — Quản lý và Đặt món Quán Cơm Chiên (Nhóm 5)

Tài liệu này mô tả định hướng kiến trúc, lựa chọn công nghệ (Tech Stack), cấu trúc thư mục, thiết kế cơ sở dữ liệu dự kiến và quy chuẩn phát triển mã nguồn được thống nhất trong **Sprint 0** trước khi bước vào **Sprint 1**.

---

## 1. Lựa chọn Công nghệ (Tech Stack) & Lý do

| Thành phần | Công nghệ lựa chọn | Lý do lựa chọn |
| :--- | :--- | :--- |
| **Ngôn ngữ lập trình** | **Python 3.12+** | Nhóm đã sử dụng xuyên suốt từ Chương 4; cú pháp rõ ràng, dễ bảo trì và có sẵn các module nghiệp vụ (`src/*_service.py`). |
| **Web Framework (Backend)** | **Flask (`>=3.0,<4.0`)** | Gọn nhẹ, dễ học, cấu trúc linh hoạt phù hợp với quy mô đồ án môn học; hỗ trợ Blueprint để chia module theo từng thành viên. |
| **Giao diện (Frontend)** | **HTML5, CSS3, JavaScript + Jinja2** | Tích hợp trực tiếp với Flask templates, không cần tách build phức tạp, đáp ứng tốt giao diện đặt món tại bàn, màn hình bếp và báo cáo. |
| **Cơ sở dữ liệu (Database)** | **SQLite (`sqlite3` chuẩn Python)** | Không cần cài đặt server DB riêng; chỉ cần 1 file `.db` chạy ổn định trên máy cả 5 thành viên ngay sau khi `git clone`. |
| **Kiểm thử (Testing)** | **`unittest` (Cấu trúc AAA)** | Thư viện chuẩn của Python, đồng bộ với **68 Unit & Integration Tests (15 tệp)** ở `tests/`, chạy nhanh không phụ thuộc công cụ ngoài. |
| **Quản lý mã nguồn & Công việc** | **Git, GitHub, Trello** | Quản lý Product Backlog & Sprint trên Trello; phân nhánh Feature Branch Workflow và Review chéo PR trên GitHub. |

---

## 2. Mô hình Kiến trúc Hệ thống (3-Layer + MVC)

Hệ thống áp dụng **Kiến trúc 3 lớp (3-Tier / Layered Architecture)** kết hợp mô hình **MVC** của Flask nhằm tách biệt rõ giao diện, điều phối request, xử lý nghiệp vụ và truy xuất dữ liệu.

- **Tầng Trình bày (Presentation Layer):** `templates/` (Jinja2 HTML) và `static/` (CSS, JS) hiển thị màn hình cho Chủ quán, Phục vụ, Bếp, Thu ngân.
- **Tầng Điều phối (Controller / Route Layer):** `src/routes/` (Flask Blueprints) nhận HTTP request, kiểm tra session/phân quyền, gọi Service và trả về giao diện hoặc JSON.
- **Tầng Nghiệp vụ (Business Logic / Service Layer):** `src/services/` kế thừa trực tiếp các lớp xử lý đã xây dựng ở Chương 4 (`MenuService`, `OrderService`, `KitchenService`, `BillingService`, `ReportService`) và kiểm tra toàn bộ quy tắc nghiệp vụ.
- **Tầng Truy xuất Dữ liệu (Data Access Layer):** `src/database/` cung cấp kết nối SQLite (`sqlite3`) và các câu truy vấn SQL có tham số hóa (parameterized queries) để tránh SQL Injection.

```mermaid
flowchart TB
    User["Người dùng (Chủ quán / Phục vụ / Bếp / Thu ngân)"]
    UI["Presentation Layer\n(Flask Templates Jinja2 + HTML/CSS/JS)"]
    Routes["Controller / Route Layer\n(src/routes/: auth, menu, order, kitchen, billing, report)"]
    Services["Business Logic / Service Layer\n(src/: MenuService, OrderService, KitchenService, BillingService, ReportService)"]
    DAL["Data Access Layer\n(src/database/db.py & schema.sql)"]
    DB[("SQLite Database\ncom_chien.db")]

    User <-->|HTTP / Form / Fetch| UI
    UI <-->|Render / API Response| Routes
    Routes <-->|Gọi nghiệp vụ & Validate| Services
    Services <-->|Đọc / Ghi bản ghi| DAL
    DAL <-->|SQL Queries| DB
```

---

## 3. Cấu trúc Thư mục Dự án (Khởi tạo tại Sprint 0, Mở rộng ở Sprint 1+)

Khung dự án đã được khởi tạo theo cấu trúc 3 lớp chuẩn hóa để cả 5 thành viên có sẵn file riêng (`src/routes/*_routes.py` và `src/*_service.py`), hạn chế xung đột khi làm song song từ Sprint 1:

```text
NHAPMON_CNPM_NHOM-5_QUAN-LY-COM-CHIEN/
├── .env.example                # Mẫu biến môi trường cục bộ
├── .gitignore                  # Bỏ qua venv, pycache, file SQLite (*.db) và instance/
├── app.py                      # Điểm khởi chạy ứng dụng Web Flask (create_app)
├── make_erd.py                 # Script sinh sơ đồ docs/diagrams/erd.png
├── requirements.txt            # Danh sách thư viện Python (Flask>=3.0,<4.0)
├── README.md                   # Thông tin tổng quan, thành viên, hướng dẫn cài đặt & ảnh demo
├── docs/                       # Tài liệu dự án (Backlog, Kiến trúc, CSDL, Kế hoạch Sprint, Wireframes, Screenshots)
│   ├── PRODUCT_BACKLOG.md
│   ├── ARCHITECTURE.md
│   ├── DATABASE.md
│   ├── SPRINT_0_PLAN.md
│   ├── SPRINT_1_PLAN.md
│   ├── DEMO_AND_REPORT_GUIDE.md
│   ├── diagrams/               # Sơ đồ ERD, Use Case tổng quát & Trạng thái bếp
│   ├── wireframes/             # 5 bản phác thảo giao diện Sprint 0
│   └── screenshots/            # 10 ảnh chụp giao diện Web App thực tế
├── src/                        # Mã nguồn Backend
│   ├── __init__.py
│   ├── config.py               # Cấu hình ứng dụng (SECRET_KEY, DATABASE_PATH)
│   ├── auth_service.py         # (US-06) Nghiệp vụ Đăng nhập, Hash & Phân quyền RBAC 4 vai trò
│   ├── menu_service.py         # (Issue #1 + US-01) Nghiệp vụ Thực đơn
│   ├── order_service.py        # (Issue #2 + US-02/07) Nghiệp vụ Đặt món & Bàn ăn
│   ├── kitchen_service.py      # (Issue #3 + US-03/08) Nghiệp vụ Trạng thái bếp & Sửa/Hủy món
│   ├── billing_service.py      # (Issue #4 + US-04/09) Nghiệp vụ Thanh toán, Giảm giá/Phụ thu & Hóa đơn
│   ├── report_service.py       # (Issue #5 + US-05/10) Nghiệp vụ Báo cáo doanh thu, Tra cứu HĐ & CSV
│   ├── database/               # Tầng truy xuất CSDL SQLite
│   │   ├── __init__.py
│   │   ├── db.py               # get_connection, init_db, get_db_summary
│   │   └── schema.sql          # Định nghĩa 6 bảng & dữ liệu mẫu bàn ăn, thực đơn
│   └── routes/                 # Tầng Controller (7 Flask Blueprints)
│       ├── __init__.py
│       ├── helpers.py          # Danh mục thông tin 5 phân hệ hiển thị trên trang chủ
│       ├── auth_routes.py      # (/login, /logout & before_app_request RBAC) — Hoàng Thái Minh
│       ├── main_routes.py      # Trang chủ (/) và API kiểm tra hệ thống (/health)
│       ├── menu_routes.py      # (/menu) Quản lý thực đơn — Hoàng Thái Minh
│       ├── order_routes.py     # (/orders, /orders/tables) Đặt món & Bàn ăn — Nguyễn Đình Mạnh
│       ├── kitchen_routes.py   # (/kitchen, /kitchen/manage-orders) Bếp & Sửa đơn — Lê Văn Chương
│       ├── billing_routes.py   # (/billing, /billing/receipt/<id>) Thanh toán — Đào Hữu Thiện
│       └── report_routes.py    # (/reports, /reports/invoices, /reports/export.csv) — Đặng Tuấn Kiệt
├── templates/                  # Giao diện HTML Jinja2 (14 tệp)
│   ├── base.html
│   ├── index.html
│   ├── auth/                   # login.html, forbidden.html
│   ├── menu/                   # index.html
│   ├── orders/                 # index.html, tables.html
│   ├── kitchen/                # index.html, modify_order.html
│   ├── billing/                # index.html, receipt.html
│   └── reports/                # index.html, invoices.html, invoice_detail.html
├── static/                     # Tài nguyên tĩnh (CSS, JS, ảnh)
│   └── css/
│       └── style.css
└── tests/                      # 15 tệp Unit Test, Web Test & E2E Test theo AAA (68 tests PASS)
    ├── __init__.py
    ├── test_app_setup.py       # (Sprint 0 - 4 tests) Kiểm thử DB 6 bảng, /, /health, 5 routes
    ├── test_menu.py            # (5 tests) + test_menu_web.py (5 tests)
    ├── test_order.py           # (6 tests) + test_order_web.py (4 tests) + test_tables_web.py (4 tests)
    ├── test_kitchen.py         # (4 tests) + test_kitchen_web.py (6 tests) + test_order_modify_web.py (3 tests)
    ├── test_billing.py         # (4 tests) + test_billing_web.py (5 tests)
    ├── test_report.py          # (8 tests) + test_report_web.py (4 tests)
    ├── test_auth_web.py        # (5 tests) Kiểm thử đăng nhập, hash & RBAC 403
    └── test_e2e_flow.py        # (1 test) Kiểm thử luồng E2E xuyên suốt 4 vai trò
```

---

## 4. Thiết kế Cơ sở Dữ liệu Dự kiến (SQLite)

Hệ thống sử dụng **6 bảng dữ liệu chính** đáp ứng toàn bộ 10 User Stories:

```mermaid
erDiagram
    USERS ||--o{ ORDERS : "tạo đơn"
    DINING_TABLES ||--o{ ORDERS : "phục vụ"
    ORDERS ||--|{ ORDER_ITEMS : "bao gồm"
    MENU_ITEMS ||--o{ ORDER_ITEMS : "được gọi"
    ORDERS ||--o| INVOICES : "thanh toán thành"
    USERS ||--o{ INVOICES : "thu ngân lập"

    USERS {
        int id PK
        string username UK
        string password_hash
        string full_name
        string role
        datetime created_at
    }

    MENU_ITEMS {
        string item_id PK
        string name UK
        float price
        string category
        string image_url
        bool available
    }

    DINING_TABLES {
        int id PK
        int table_number UK
        int capacity
        string status
    }

    ORDERS {
        int id PK
        int table_id FK
        int waiter_id FK
        string status
        datetime created_at
    }

    ORDER_ITEMS {
        int id PK
        int order_id FK
        string menu_item_id FK
        int quantity
        float unit_price
        string note
        string kitchen_status
    }

    INVOICES {
        int id PK
        int order_id FK
        int cashier_id FK
        float subtotal
        float discount
        float surcharge
        float total_amount
        float amount_received
        float change_amount
        string payment_method
        datetime paid_at
    }
```

### Mô tả ngắn các bảng:
1. **`users`:** Lưu tài khoản nhân sự và vai trò (`ADMIN`, `WAITER`, `KITCHEN`, `CASHIER`).
2. **`menu_items`:** Lưu danh sách món cơm chiên/đồ uống, giá bán, danh mục, ảnh và cờ `available` (còn/hết món).
3. **`dining_tables`:** Quản lý số bàn, sức chứa và trạng thái (`'Trống'`, `'Đang phục vụ'`, `'Chờ thanh toán'`).
4. **`orders`:** Lưu thông tin đơn hàng theo bàn (`OPEN`, `COMPLETED`, `CANCELLED`).
5. **`order_items`:** Chi tiết từng món trong đơn, ghi chú chế biến và trạng thái bếp (`Chờ chế biến` → `Đang chế biến` → `Hoàn thành`).
6. **`invoices`:** Hóa đơn đã thanh toán, lưu tổng tiền, giảm giá, phụ thu, tiền khách đưa, tiền thừa và thời điểm thanh toán để thống kê doanh thu.

---

## 5. Luồng Xử lý Nghiệp vụ Cốt lõi (End-to-End)

```mermaid
sequenceDiagram
    actor PV as Phục vụ
    participant Web as Flask App / OrderService
    participant Kitchen as KitchenService
    actor Bep as Nhân viên Bếp
    actor TN as Thu ngân
    participant Billing as BillingService
    participant Report as ReportService

    PV->>Web: Chọn bàn trống + chọn món cơm chiên + ghi chú
    Web-->>Web: Kiểm tra món còn hàng & lưu Order (Chờ chế biến)
    Web->>Kitchen: Đẩy phiếu món lên màn hình bếp
    Bep->>Kitchen: Chuyển trạng thái "Đang chế biến" -> "Hoàn thành"
    Kitchen-->>PV: Hiển thị món đã hoàn thành để mang ra bàn
    TN->>Billing: Chọn bàn cần thanh toán & nhập tiền khách đưa
    Billing-->>Billing: Tính tổng tiền, tiền thừa & lưu Invoice (COMPLETED)
    Billing-->>Web: Trả trạng thái bàn về "Trống"
    Report->>Billing: Tổng hợp các hóa đơn COMPLETED theo ngày/tháng
```

---

## 6. Quy chuẩn Làm việc Nhóm trên Git & Kiểm thử

1. **Bảo vệ nhánh `main`:** Không code trực tiếp trên `main`. Mọi thay đổi đều thực hiện trên nhánh riêng (`feature/<ten-chuc-nang>` hoặc `fix/<ten-loi>`).
2. **Pull Request & Review chéo:** Mỗi PR cần có mô tả rõ ràng, liên kết Issue tương ứng và phải có ít nhất **1 thành viên khác Review & Approve** trước khi merge vào `main`.
3. **Unit Test bắt buộc:** Mọi logic nghiệp vụ mới/sửa đổi phải đi kèm Unit Test theo cấu trúc **AAA (`Arrange - Act - Assert`)** trong `tests/` và chạy `python -m unittest discover -s tests -v` pass 100% trước khi merge.
