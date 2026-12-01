# Bộ thư mục Mẫu Tham khảo Sprint 1 theo từng Thành viên — Nhóm 5

Thư mục này chia sẵn code tham khảo chuẩn hóa 100% theo **6 bảng SQLite trong `src/database/schema.sql`** thành **5 thư mục độc lập (không trùng file giữa các thành viên)** để cả nhóm copy về nhánh riêng, hiểu rõ luồng dữ liệu và merge vào `main` mà không bị xung đột hay lệch thiết kế.

| Thư mục | Thành viên phụ trách | User Stories | Nhánh Git đề xuất |
| :--- | :--- | :--- | :--- |
| `01_Hoang_Thai_Minh_US01_US06/` | Hoàng Thái Minh (`@hoangthaiminh2007-dot`) | `US-01` (Thực đơn) + `US-06` (Đăng nhập/Phân quyền) + CSS/Layout chung | `feature/sprint1-menu-web` |
| `02_Nguyen_Dinh_Manh_US02_US07/` | Nguyễn Đình Mạnh (`@manhhk6782-wq`) | `US-02` (Đặt món tại bàn) + `US-07` (Quản lý & chuyển bàn) | `feature/sprint1-order-web` |
| `03_Le_Van_Chuong_US03_US08/` | Lê Văn Chương (`@chuonglevan186-prog`) | `US-03` (Màn hình bếp FIFO) + `US-08` (Gọi thêm/Hủy món) | `feature/sprint1-kitchen-web` |
| `04_Dao_Huu_Thien_US04_US09/` | Đào Hữu Thiện (`@tdaohuu4-glitch`) | `US-04` (Thanh toán & hóa đơn) + `US-09` (Giảm giá & phụ thu) | `feature/sprint1-billing-web` |
| `05_Dang_Tuan_Kiet_US05_US10/` | Đặng Tuấn Kiệt (`@dangkiet-web`) | `US-05` (Báo cáo doanh thu & Top món) + `US-10` (Lịch sử HĐ & Xuất CSV) | `feature/sprint1-report-web` |

## Quy tắc sử dụng nhanh
1. Mỗi thành viên mở file `HUONG_DAN.md` bên trong thư mục của mình.
2. Luôn tạo nhánh `feature/sprint1-...` từ `main`, copy các thư mục con (`src/`, `templates/`, `tests/`...) vào thư mục gốc dự án (không sửa file của thành viên khác).
3. Chạy `python -m unittest discover -s tests -v` đảm bảo **PASS 100%** và chạy thử `python app.py` trên trình duyệt trước khi mở Pull Request.
4. Sau khi cả 5 phân hệ đã merge hoàn chỉnh vào `main`, nhóm có thể xóa thư mục `sprint1_packages/` ở bước tích hợp cuối (`S1-INT`) để giữ kho mã nguồn gọn gàng.
