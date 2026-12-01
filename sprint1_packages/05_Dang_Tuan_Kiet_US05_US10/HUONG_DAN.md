# Hướng dẫn Sprint 1 — Đặng Tuấn Kiệt (`@dangkiet-web`)

- **Phạm vi:**
  - **Chặng 1 (`US-05` — 5 SP):** Báo cáo & thống kê doanh thu ngày/tháng (`/reports`: tổng đơn `COMPLETED`, tổng món, tổng doanh thu, biểu đồ theo ngày, Top món bán chạy, lọc khoảng ngày & bắt lỗi ngày không hợp lệ).
  - **Chặng 2 (`US-10` — 3 SP):** Tra cứu lịch sử hóa đơn (`/reports/invoices`, `/reports/invoices/<id>`) & nút **Xuất báo cáo CSV** (`/reports/export.csv` định dạng UTF-8 BOM mở chuẩn tiếng Việt trên Excel).

## Các bước thực hiện
1. Kéo bản mới nhất và tạo nhánh riêng:
   ```bash
   git checkout main
   git pull origin main
   git checkout -b feature/sprint1-report-web
   ```
2. Copy toàn bộ thư mục `src/`, `templates/`, `tests/` trong `sprint1_packages/05_Dang_Tuan_Kiet_US05_US10/` vào thư mục gốc repo.
3. Chạy kiểm thử (giữ pass toàn bộ 31 tests cũ + 4 tests mới):
   ```bash
   python -m unittest discover -s tests -v
   ```
4. Chạy `python app.py`, kiểm tra `http://127.0.0.1:5000/reports`, `/reports/invoices` và tải thử `/reports/export.csv`.
5. Commit, push nhánh và mở PR nhờ Hoàng Thái Minh review.
