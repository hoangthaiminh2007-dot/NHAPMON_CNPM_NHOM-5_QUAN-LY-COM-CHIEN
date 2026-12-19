# Kế hoạch Sprint 1 (Phát triển & Hoàn thiện Toàn bộ Tính năng) — Nhóm 5

- **Mục tiêu Sprint 1:** Hoàn thiện toàn bộ **10 User Stories (47 SP)** của sản phẩm Web App chạy thật trên Flask + SQLite, chia thành **2 chặng liên tiếp** để mỗi thành viên phụ trách **trọn gói 1 phân hệ dọc** *(1 tính năng cốt lõi P1 ở Chặng 1 + 1 tính năng mở rộng cùng phân hệ ở Chặng 2)*, tối ưu tốc độ phối hợp và hạn chế tối đa xung đột Git.
- **Trạng thái hiện tại:** **Hoàn thành 100% (10/10 User Stories + Tích hợp `S1-INT` = 50 SP, 68/68 tests PASS).**
- **Thời gian thực hiện:** **01/12/2026 → 08/12/2026** *(sẵn sàng demo trước buổi thực hành Thứ 4 ngày 09/12/2026)*.
  - **Mốc 1 — Chặng 1 (Core MVP End-to-End):** Hoàn thành & mở PR cho `US-01` → `US-05` trước **22h00 Thứ 6, 04/12/2026**.
  - **Mốc 2 — Chặng 2 (Mở rộng hoàn thiện):** Hoàn thành & mở PR cho `US-06` → `US-10` trước **22h00 Thứ 2, 07/12/2026**.
  - **Mốc 3 — Tích hợp & Demo nội bộ (`S1-INT`):** Ghép luồng End-to-End, fix bug, chạy 100% test PASS trước **22h00 Thứ 3, 08/12/2026**.
- **Trello Board:** https://trello.com/b/YFeM5jjH/nh%C3%B3m-5-h%E1%BB%87-th%E1%BB%91ng-qu%E1%BA%A3n-l%C3%BD-c%C6%A1m-chi%C3%AAn
- **GitHub Repository:** https://github.com/hoangthaiminh2007-dot/NHAPMON_CNPM_NHOM-5_QUAN-LY-COM-CHIEN

---

## 1. Bảng phân công tổng thể Sprint 1 (10 US + Tích hợp = 50 SP)

| Thành viên | GitHub | Chặng 1 — Core MVP (Hạn: 04/12 22h) | Chặng 2 — Mở rộng hoàn thiện (Hạn: 07/12 22h) | Tổng SP | Người Review PR |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **Hoàng Thái Minh** *(Scrum Master)* | `@hoangthaiminh2007-dot` | **US-01 (5 SP):** Quản lý thực đơn `/menu` *(xong sớm **02/12** làm chuẩn mẫu)* | **US-06 (5 SP):** Đăng nhập & phân quyền 4 vai trò + **S1-INT (3 SP)** ghép luồng | **13 SP** | Đào Hữu Thiện / Lê Văn Chương |
| **Nguyễn Đình Mạnh** *(Có Backup)* | `@manhhk6782-wq` | **US-02 (8 SP):** Đặt món nhanh tại bàn `/orders` | **US-07 (3 SP):** Quản lý danh sách & sơ đồ bàn ăn | **11 SP** | Lê Văn Chương / Hoàng Thái Minh |
| **Lê Văn Chương** | `@chuonglevan186-prog` | **US-03 (5 SP):** Màn hình bếp `/kitchen` (FIFO + đổi trạng thái) | **US-08 (5 SP):** Gọi thêm / chỉnh sửa / hủy món trong đơn đang mở | **10 SP** | Hoàng Thái Minh |
| **Đào Hữu Thiện** | `@tdaohuu4-glitch` | **US-04 (5 SP):** Thanh toán & xuất hóa đơn `/billing` | **US-09 (3 SP):** Giảm giá (% / VND) & phụ thu khi thanh toán | **8 SP** | Đặng Tuấn Kiệt |
| **Đặng Tuấn Kiệt** | `@dangkiet-web` | **US-05 (5 SP):** Báo cáo doanh thu & Top món bán chạy `/reports` | **US-10 (3 SP):** Tra cứu lịch sử hóa đơn & xuất báo cáo CSV | **8 SP** | Hoàng Thái Minh |

---

## 2. Phương án Kiểm soát Rủi ro & Dự phòng (Backup Plan cho `US-02` / `US-07`)

Do tính đến ngày `01/12/2026`, Nguyễn Đình Mạnh (`@manhhk6782-wq`) chưa có commit/PR cho Issue #2 và `S0-07`, trong khi **`US-02` (Đặt món tại bàn)** là mắt xích trung tâm tạo dữ liệu cho cả Bếp (`US-03`), Thanh toán (`US-04`) và Báo cáo (`US-05`), nhóm áp dụng mốc kiểm soát cứng:

- **Mốc chốt (Checkpoint):** **21h00 Thứ 4, ngày 02/12/2026**.
- **Điều kiện tiếp tục:** Mạnh xác nhận tham gia, tạo nhánh `feature/sprint1-order-web` và đẩy ít nhất commit khung đầu tiên lên GitHub trước mốc chốt.
- **Kích hoạt Backup ngay nếu quá mốc chốt mà không có phản hồi/commit:**
  1. **Hoàng Thái Minh** nhận ngay phần Backend SQLite + Route `/orders` của **`US-02`** (hoàn thành trước `04/12`) để thông luồng toàn hệ thống.
  2. **Lê Văn Chương** hỗ trợ kiểm thử liên thông giữa `/orders` và `/kitchen`.
  3. **Đào Hữu Thiện** hỗ trợ bổ sung phần quản lý bàn cơ bản (`US-07`) nếu còn dư thời gian ở Chặng 2.
  4. Ghi nhận minh bạch tỷ lệ đóng góp thực tế trên GitHub/Trello để báo cáo giảng viên khi đánh giá nhóm.

---

## 3. Phân rã Nhiệm vụ Kỹ thuật chi tiết (Technical Task Breakdown)

### 3.1. Hoàng Thái Minh (`@hoangthaiminh2007-dot`)
- **Chặng 1 — `US-01` Quản lý thực đơn (`/menu`) — Nhánh `feature/sprint1-menu-web` (Xong sớm: 02/12 để làm mẫu)**
  - [x] T1.1: Viết tầng truy xuất SQLite bảng `menu_items` (giữ tương thích ngược 5 tests cũ trong `tests/test_menu.py`).
  - [x] T1.2: Cài đặt `src/routes/menu_routes.py`: danh sách món, lọc theo danh mục & trạng thái còn/hết món, thêm/sửa/xóa món, nút bật/tắt nhanh `available` (`1`/`0`), validate tên trùng/rỗng và giá `<= 0`.
  - [x] T1.3: Dựng giao diện `templates/menu/index.html` dựa theo `docs/wireframes/02_Quan_ly_thuc_don.png`.
  - [x] T1.4: Viết test Web + SQLite (`tests/test_menu_web.py`, tối thiểu 4 tests AAA) và mở PR làm chuẩn mẫu cho cả nhóm.
- **Chặng 2 — `US-06` Đăng nhập & Phân quyền (`/auth`) — Nhánh `feature/sprint1-auth-roles` (Hạn: 07/12)**
  - [x] T6.1: Tạo `src/auth_service.py` dùng `werkzeug.security` (`generate_password_hash` / `check_password_hash`), seed 4 tài khoản mẫu (`admin`, `waiter`, `kitchen`, `cashier`) vào bảng `users`.
  - [x] T6.2: Tạo `src/routes/auth_routes.py` (`/login`, `/logout`) + hook kiểm tra phân quyền bảo vệ các phân hệ đúng vai trò (chỉ `ADMIN` vào `/menu` và `/reports`).
  - [x] T6.3: Dựng giao diện `templates/auth/login.html` theo `docs/wireframes/01_Dang_nhap.png`, hiển thị người đang đăng nhập & nút đăng xuất trên thanh điều hướng `templates/base.html`.
  - [x] T6.4: Viết test đăng nhập đúng/sai & kiểm tra chặn quyền 403/redirect (`tests/test_auth_web.py`).

### 3.2. Nguyễn Đình Mạnh (`@manhhk6782-wq`) *(đã hoàn thành ở PR #20)*
- **Chặng 1 — `US-02` Đặt món nhanh tại bàn (`/orders`) — Nhánh `feature/sprint1-order-web` (Hạn: 04/12)**
  - [x] T2.1: Viết tầng SQLite đọc bàn `dining_tables`, đọc món đang `available = 1` từ `menu_items`, tạo bản ghi `orders` (`status='OPEN'`) + `order_items` (`kitchen_status='Chờ chế biến'`), đồng thời cập nhật bàn thành `'Đang phục vụ'`.
  - [x] T2.2: Cài đặt `src/routes/order_routes.py`: chọn bàn trống, thêm nhiều món kèm số lượng & ghi chú, hiển thị tạm tính, chặn gửi đơn rỗng/chưa chọn bàn/món hết hàng.
  - [x] T2.3: Dựng giao diện `templates/orders/index.html` theo `docs/wireframes/03_Dat_mon.png`.
  - [x] T2.4: Viết test Web + SQLite (`tests/test_order_web.py`, tối thiểu 4 tests AAA) & giữ pass 6 tests cũ.
- **Chặng 2 — `US-07` Quản lý danh sách & trạng thái bàn ăn — Nhánh `feature/sprint1-order-web` (PR #20)**
  - [x] T7.1: Bổ sung CRUD bàn ăn (thêm/sửa/xóa số bàn & sức chứa), chặn xóa bàn đang có đơn `OPEN`.
  - [x] T7.2: Hiển thị sơ đồ bàn trực quan phân màu (`Trống` / `Đang phục vụ` / `Chờ thanh toán`) + chức năng chuyển bàn cho đơn đang mở.
  - [x] T7.3: Viết test quản lý & chuyển bàn (`tests/test_tables_web.py`).

### 3.3. Lê Văn Chương (`@chuonglevan186-prog`) *(PR #18)*
- **Chặng 1 — `US-03` Màn hình bếp (`/kitchen`) — Nhánh `feature/sprint1-kitchen-web` (Hạn: 04/12)**
  - [x] T3.1: Viết truy vấn SQLite lấy danh sách phiếu món (`order_items` JOIN `orders`, `dining_tables`, `menu_items`) cho các đơn `OPEN`, sắp xếp FIFO theo `orders.created_at ASC, order_items.id ASC`.
  - [x] T3.2: Cài đặt `src/routes/kitchen_routes.py`: lọc theo trạng thái (`Chờ chế biến`, `Đang chế biến`, `Hoàn thành`), cập nhật trạng thái đúng luồng 1 chiều và chặn nhảy cóc từ `Chờ chế biến` → `Hoàn thành`.
  - [x] T3.3: Dựng giao diện `templates/kitchen/index.html` theo `docs/wireframes/04_Man_hinh_bep.png` (nút chuyển trạng thái rõ ràng, hiện số bàn, tên món, số lượng, ghi chú).
  - [x] T3.4: Viết test Web + SQLite (`tests/test_kitchen_web.py`, tối thiểu 4 tests AAA) & giữ pass 4 tests cũ.
- **Chặng 2 — `US-08` Chỉnh sửa, gọi thêm hoặc hủy món trong đơn đang mở — Nhánh `feature/sprint1-kitchen-web` (PR #18)**
  - [x] T8.1: Cho phép thêm món bổ sung vào đơn `OPEN` hiện tại của bàn và tự động đẩy xuống màn hình bếp (`Chờ chế biến`).
  - [x] T8.2: Cho phép hủy món (`DELETE` khỏi `order_items`) **chỉ khi** `kitchen_status == 'Chờ chế biến'`; khóa thao tác hủy và báo lỗi rõ nếu bếp đã chuyển sang `'Đang chế biến'` hoặc `'Hoàn thành'`.
  - [x] T8.3: Cập nhật lại tổng tiền tạm tính & viết test đầy đủ cho gọi thêm / hủy hợp lệ / chặn hủy sai trạng thái (`tests/test_order_modify_web.py`).

### 3.4. Đào Hữu Thiện (`@tdaohuu4-glitch`) *(PR #17)*
- **Chặng 1 — `US-04` Thanh toán & xuất hóa đơn (`/billing`) — Nhánh `feature/sprint1-billing-web` (Hạn: 04/12)**
  - [x] T4.1: Viết truy vấn SQLite lấy danh sách bàn đang có đơn `OPEN`, tính `subtotal = SUM(quantity * unit_price)` từ `order_items`.
  - [x] T4.2: Cài đặt `src/routes/billing_routes.py`: chọn phương thức `Tiền mặt` (nhập tiền khách đưa, tự tính `change_amount`) hoặc `Chuyển khoản`; chặn thanh toán đơn rỗng hoặc `amount_received < total_amount`.
  - [x] T4.3: Khi xác nhận thanh toán trong cùng transaction SQLite: lưu bản ghi `invoices`, cập nhật `orders.status = 'COMPLETED'`, trả `dining_tables.status = 'Trống'`.
  - [x] T4.4: Dựng giao diện `templates/billing/index.html` & trang hóa đơn `templates/billing/receipt.html` theo `docs/wireframes/05_Thanh_toan_bao_cao.png`, viết test `tests/test_billing_web.py`.
- **Chặng 2 — `US-09` Giảm giá & phụ thu khi thanh toán — Nhánh `feature/sprint1-billing-web` (PR #17)**
  - [x] T9.1: Hỗ trợ nhập giảm giá theo `%` (`0–100%`) hoặc số tiền cố định (VND) và khoản phụ thu (`>= 0`, VD: hộp mang về, thêm topping).
  - [x] T9.2: Validate không cho giảm âm hoặc > 100%, đảm bảo `total_amount = max(0, subtotal - discount + surcharge)` không nhỏ hơn 0; lưu đủ vào `invoices.discount`, `invoices.surcharge` và in rõ trên hóa đơn.
  - [x] T9.3: Viết test cho giảm giá %, giảm giá tiền mặt, phụ thu và các ca lỗi biên.

### 3.5. Đặng Tuấn Kiệt (`@dangkiet-web`) *(PR #16)*
- **Chặng 1 — `US-05` Báo cáo & thống kê doanh thu (`/reports`) — Nhánh `feature/sprint1-report-web` (Hạn: 04/12)**
  - [x] T5.1: Viết truy vấn SQLite tổng hợp từ `invoices` JOIN `orders` (`status = 'COMPLETED'`) và `order_items` JOIN `menu_items`: tổng số đơn, tổng số món, tổng doanh thu theo ngày/tháng và **Top món bán chạy** theo số lượng & doanh thu.
  - [x] T5.2: Cài đặt `src/routes/report_routes.py`: bộ lọc khoảng ngày `start_date` – `end_date` (validate định dạng `YYYY-MM-DD` và chặn `start_date > end_date`).
  - [x] T5.3: Dựng giao diện `templates/reports/index.html` theo `docs/wireframes/05_Thanh_toan_bao_cao.png` (thẻ KPI tổng quan + bảng doanh thu ngày/tháng + bảng Top món bán chạy).
  - [x] T5.4: Viết test Web + SQLite (`tests/test_report_web.py`, tối thiểu 4 tests AAA) & giữ pass 8 tests cũ.
- **Chặng 2 — `US-10` Tra cứu lịch sử hóa đơn & xuất CSV — Nhánh `feature/sprint1-report-web` (PR #16)**
  - [x] T10.1: Bổ sung trang/khu vực tra cứu hóa đơn cũ theo mã hóa đơn, số bàn hoặc ngày thanh toán + mở xem chi tiết danh sách món, giảm giá, phụ thu và tổng tiền của từng hóa đơn.
  - [x] T10.2: Thêm route `/reports/export.csv` tải file báo cáo doanh thu định dạng **UTF-8 with BOM (`utf-8-sig`)** mở trực tiếp không lỗi font trên Excel.
  - [x] T10.3: Viết test tra cứu hóa đơn & kiểm tra nội dung/header response CSV.

### 3.6. Tích hợp & Kiểm thử tổng thể (`S1-INT` — Cả nhóm, Hoàng Thái Minh điều phối — Hạn: 08/12)
- [x] Gộp đủ các PR Chặng 1 & Chặng 2 vào `main`, xử lý triệt để mọi lỗi giao diện/CSDL phát sinh.
- [x] Viết bộ kiểm thử End-to-End (`tests/test_e2e_flow.py`) kiểm tra liền mạch: *Đăng nhập → Thêm món → Đặt món tại bàn → Bếp chế biến → Thanh toán (có giảm giá) → Xem báo cáo doanh thu & xuất CSV*.
- [x] Cập nhật `README.md` (hướng dẫn chạy Web App, tài khoản demo 4 vai trò, ảnh chụp giao diện thực tế) để sẵn sàng báo cáo giảng viên.

---

## 4. Quy ước Kỹ thuật Chung để Code Song Song Không Xung Đột

1. **Chuẩn 6 bảng SQLite duy nhất:** Mọi câu lệnh SQL phải tuân thủ đúng tên bảng, tên cột và giá trị `CHECK` trong `src/database/schema.sql` và `docs/DATABASE.md`:
   - `menu_items.available`: `1` (Còn món) / `0` (Hết món)
   - `dining_tables.status`: `'Trống'` | `'Đang phục vụ'` | `'Chờ thanh toán'`
   - `orders.status`: `'OPEN'` | `'COMPLETED'` | `'CANCELLED'`
   - `order_items.kitchen_status`: `'Chờ chế biến'` | `'Đang chế biến'` | `'Hoàn thành'`
   - `invoices.payment_method`: `'Tiền mặt'` | `'Chuyển khoản'`
   - Luôn dùng `get_connection(current_app.config["DATABASE_PATH"])` và truy vấn tham số hóa (`?`) để tránh SQL Injection.
2. **Tách biệt thư mục giao diện & test:**
   - Mỗi phân hệ đặt template trong thư mục riêng: `templates/menu/`, `templates/orders/`, `templates/kitchen/`, `templates/billing/`, `templates/reports/`, `templates/auth/` (kế thừa `templates/base.html`).
   - Không sửa file `src/routes/<module_khac>_routes.py` hay `src/database/schema.sql` nếu chưa thống nhất trong nhóm.
   - Giữ nguyên tương thích ngược cho **31 tests hiện có**; test mới đặt trong `tests/test_<module>_web.py` dùng `create_app({"DATABASE_PATH": temp_db_path, "TESTING": True})`.
3. **Định nghĩa Hoàn thành (Definition of Done — DoD) cho mỗi thẻ Trello:**
   - Chạy thực tế ổn định trên `python app.py`, dữ liệu lưu bền vững vào SQLite.
   - Đạt 100% Acceptance Criteria trong `docs/PRODUCT_BACKLOG.md`.
   - Chạy `python -m unittest discover -s tests -v` **PASS 100%**.
   - Tạo PR từ nhánh `feature/sprint1-...`, được người phụ trách Review chéo bấm **Approve** và merge sạch vào `main`.
   - Kéo thẻ Trello sang `Sprint 1 - Review / Testing` khi mở PR và sang `Done (Hoàn thành)` sau khi merge.

---

## 5. Lịch trình thực hiện Sprint 1 (01/12 – 08/12/2026)

| Ngày | Mục tiêu chính |
| :--- | :--- |
| **Thứ 3 (01/12)** | Merge PR #15 (chuẩn hóa ERD/CSDL), chốt kế hoạch Sprint 1 trên Trello & giao nhiệm vụ 2 chặng cho cả nhóm. |
| **Thứ 4 (02/12)** | Thực hành online với thầy; **Minh hoàn thành sớm `US-01` (`/menu`)** làm code mẫu; **21h00 Checkpoint Mạnh** (kích hoạt Backup `US-02` nếu cần). |
| **Thứ 5 (03/12)** | Cả nhóm triển khai code Chặng 1 (`US-02`, `US-03`, `US-04`, `US-05`) bám chuẩn SQLite + mẫu `US-01`. |
| **Thứ 6 (04/12)** | **22h00 Hạn Chặng 1:** Mở PR toàn bộ 5 tính năng Core (`US-01` → `US-05`), review chéo & merge vào `main`. |
| **Thứ 7 (05/12)** | Test ghép luồng End-to-End Chặng 1 (Đặt món → Bếp → Thanh toán → Báo cáo); bắt đầu Chặng 2 (`US-06` → `US-10`). |
| **Chủ nhật (06/12)** | Code hoàn thiện Chặng 2 (Đăng nhập/Phân quyền, Bàn ăn, Gọi thêm/Hủy món, Giảm giá/Phụ thu, Lịch sử HĐ & CSV). |
| **Thứ 2 (07/12)** | **22h00 Hạn Chặng 2:** Mở PR toàn bộ `US-06` → `US-10`, review chéo & merge vào `main`. |
| **Thứ 3 (08/12)** | Hoàn thành `S1-INT`: test E2E tổng thể, dọn bug giao diện, cập nhật `README.md` & chạy thử kịch bản demo cho buổi Thứ 4 (09/12). |
