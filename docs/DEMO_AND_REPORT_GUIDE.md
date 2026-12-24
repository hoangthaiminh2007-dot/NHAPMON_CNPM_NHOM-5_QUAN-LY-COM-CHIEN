# Kịch bản Demo 4 Vai trò & Phân công Báo cáo Cuối kỳ — Nhóm 5

Tài liệu này dùng cho bước chốt Sprint 1 (`S1-INT`) và buổi báo cáo/vấn đáp cuối môn **Nhập môn Công nghệ Phần mềm** — đề tài **Hệ thống Quản lý và Đặt món Quán Cơm Chiên**.

---

## 1. Kịch bản Demo trực tiếp End-to-End (5–7 phút)

### Chuẩn bị trước khi trình bày
```bash
git checkout main
git pull origin main
pip install -r requirements.txt
python -m unittest discover -s tests -v   # Kỳ vọng: 68/68 tests PASS 100%
python app.py                             # Mở http://127.0.0.1:5000/login
```

### Luồng trình diễn 5 bước xuyên suốt 4 vai trò (10/10 User Stories)

| Bước | Tài khoản đăng nhập | Màn hình & Thao tác demo | User Story chứng minh |
| :---: | :--- | :--- | :--- |
| **1** | `admin` / `admin123` *(Chủ quán)* | Mở `/menu`: thêm món mới (VD: `M04` — *Cơm chiên cá mặn*, `55.000đ`), thử nhập giá `0` để chứng minh bắt lỗi, đánh dấu 1 món (`M03`) thành **Hết món**, lọc theo danh mục `Cơm chiên`. Đăng xuất. | `US-01`, `US-06` |
| **2** | `waiter` / `waiter123` *(Phục vụ)* | Thử truy cập `/menu` hoặc `/reports` → hiện **HTTP 403** (chứng minh phân quyền). Vào `/orders`: thấy món `M03` bị khóa không chọn được; chọn **Bàn 01**, đặt `2 × Cơm chiên cá mặn (Ít cay)` + `1 × Trà đá`, bấm **Gửi đơn xuống bếp**. Vào `/orders/tables`: xem sơ đồ bàn đổi màu, **chuyển Bàn 01 → Bàn 04**. Vào `/kitchen/manage-orders`: gọi thêm `1 × Cơm chiên Dương Châu`. Đăng xuất. | `US-06`, `US-02`, `US-07`, `US-08` |
| **3** | `kitchen` / `kitchen123` *(Bếp)* | Mở `/kitchen`: thấy phiếu món Bàn 04 xếp đúng thứ tự FIFO kèm ghi chú *Ít cay*. Bấm chuyển *Cơm chiên cá mặn*: `Chờ chế biến` → `Đang chế biến` → `Hoàn thành`. Mở `/kitchen/manage-orders`: chứng minh món đã nấu **bị khóa hủy**, còn món `Trà đá` đang `Chờ chế biến` thì **hủy thành công** và tạm tính tự cập nhật. Đăng xuất. | `US-03`, `US-08` |
| **4** | `cashier` / `cashier123` *(Thu ngân)* | Mở `/billing`: chọn **Bàn 04**, thử nhập giảm giá `120%` hoặc tiền khách đưa nhỏ hơn tổng để chứng minh validate; sau đó chọn **Giảm 10%**, **Phụ thu 5.000đ** (hộp mang về), phương thức **Tiền mặt**, nhập tiền khách đưa và xác nhận thanh toán → xem trang **Hóa đơn in (`/billing/receipt/1`)** và kiểm tra Bàn 04 đã tự trả về **Trống**. Đăng xuất. | `US-04`, `US-09` |
| **5** | `admin` / `admin123` *(Chủ quán)* | Mở `/reports`: xem KPI tổng doanh thu, biểu đồ theo ngày, doanh thu tháng, Top món bán chạy; thử lọc `start_date > end_date` để chứng minh bắt lỗi ngày. Vào `/reports/invoices` tìm hóa đơn theo **Bàn 04** và mở xem chi tiết. Bấm **Xuất CSV** (`/reports/export.csv`) và mở bằng Excel không lỗi font tiếng Việt. | `US-05`, `US-10` |

---

## 2. Câu hỏi Vấn đáp dự kiến theo từng Thành viên

Mỗi thành viên cần nắm rõ luồng code của chính phân hệ mình trước khi bảo vệ:

- **Hoàng Thái Minh (`US-01`, `US-06`):**
  - Mật khẩu lưu ở đâu và bảo mật thế nào? → `users.password_hash` dùng `werkzeug.security.generate_password_hash` / `check_password_hash` trong `src/auth_service.py`.
  - Phân quyền chặn truy cập trái phép hoạt động ra sao? → Hook `before_app_request` trong `src/routes/auth_routes.py` kiểm tra `ROLE_ROUTE_RULES` và trả `403` khi sai vai trò.
  - Tại sao không xóa được món đã từng có trong đơn hàng? → Do khóa ngoại `order_items.menu_item_id → menu_items.item_id` (`PRAGMA foreign_keys = ON`), `MenuRepository.delete_item` bắt `sqlite3.IntegrityError` và gợi ý chuyển sang `Hết món`.
- **Nguyễn Đình Mạnh (`US-02`, `US-07`):**
  - Hệ thống ngăn đặt món hết hàng ở những tầng nào? → Cả giao diện (`disabled` input) lẫn tầng nghiệp vụ SQLite (`OrderRepository.create_and_submit_order` kiểm tra `menu_row["available"]`).
  - Khi chuyển bàn, các bảng nào trong SQLite được cập nhật? → Cập nhật đồng thời `orders.table_id`, bàn cũ về `'Trống'`, bàn mới thành `'Đang phục vụ'` trong 1 transaction (`commit`/`rollback`).
- **Lê Văn Chương (`US-03`, `US-08`):**
  - Làm sao đảm bảo bếp không nhảy cóc từ `Chờ chế biến` sang thẳng `Hoàn thành`? → `NEXT_STATUS` chỉ cho chuyển 1 chiều (`Chờ chế biến → Đang chế biến → Hoàn thành`), `KitchenRepository.update_ticket_status` kiểm tra và raise `ValueError`.
  - Điều kiện để nhân viên được phép hủy món trong đơn đang mở? → Chỉ khi `orders.status == 'OPEN'` và `order_items.kitchen_status == 'Chờ chế biến'`.
- **Đào Hữu Thiện (`US-04`, `US-09`):**
  - Khi thanh toán hoàn tất, 3 thao tác CSDL nào xảy ra cùng lúc? → `INSERT INTO invoices`, `UPDATE orders SET status = 'COMPLETED'`, và `UPDATE dining_tables SET status = 'Trống'` trong 1 transaction SQLite.
  - Nếu giảm giá cố định lớn hơn tạm tính thì tổng tiền có bị âm không? → Không, `BillingRepository.calculate_final_amounts` kẹp giá trị bằng `max(0.0, subtotal - discount + surcharge)`.
- **Đặng Tuấn Kiệt (`US-05`, `US-10`):**
  - Đơn hàng đang `OPEN` hoặc `CANCELLED` có bị cộng nhầm vào doanh thu không? → Không, mọi truy vấn trong `ReportRepository` đều lọc `WHERE o.status = 'COMPLETED'`.
  - Tại sao xuất CSV mở bằng Excel không bị lỗi font tiếng Việt? → Encode với UTF-8 BOM (`utf-8-sig`) và header `Content-Type: text/csv; charset=utf-8-sig`.

---

## 3. Phân công Hoàn thiện Báo cáo & Slide Cuối kỳ

| Phần nội dung | Phụ trách | Sản phẩm cần nộp |
| :--- | :--- | :--- |
| **Chương 1–2:** Tổng quan đề tài, Product Backlog (10 US, 47 SP), Kiến trúc 3 lớp + MVC & Quy trình Scrum (Sprint 0 → Sprint 1) | **Hoàng Thái Minh** | Tổng hợp từ `PRODUCT_BACKLOG.md`, `ARCHITECTURE.md`, `SPRINT_0_PLAN.md`, `SPRINT_1_PLAN.md` + ảnh chụp Trello Board & lịch sử PR GitHub. |
| **Chương 3:** Thiết kế CSDL (6 bảng, PK/FK, ERD) & Phân hệ Báo cáo doanh thu / CSV | **Đặng Tuấn Kiệt** | Nội dung từ `DATABASE.md`, `docs/diagrams/erd.png` + ảnh chụp `/reports`, `/reports/invoices` và file Excel mở từ CSV. |
| **Chương 4:** Thiết kế Giao diện (5 Wireframes đối chiếu giao diện thật) & Slide thuyết trình | **Đào Hữu Thiện** | Đối chiếu 5 ảnh trong `docs/wireframes/` với giao diện thực tế + ảnh `/billing`, hóa đơn in + bộ Slide trình chiếu (10–12 slide). |
| **Chương 5:** Luồng nghiệp vụ Bếp, Use Case & Đảm bảo chất lượng (Kiểm thử AAA) | **Lê Văn Chương** | Chèn 2 sơ đồ `docs/diagrams/usecase_tong_quat.png`, `trang_thai_don_hang_bep.png`, ảnh `/kitchen`, bảng tổng hợp **68/68 Unit/Web Tests PASS**. |
| **Chương 6:** Hướng dẫn cài đặt, sử dụng (User Guide) & Video demo ngắn | **Nguyễn Đình Mạnh** *(hoặc nhóm hỗ trợ nếu kích hoạt Backup)* | Hướng dẫn chạy từng bước trên Windows/macOS, ảnh chụp `/orders` & `/orders/tables`, video demo 2–3 phút. |
