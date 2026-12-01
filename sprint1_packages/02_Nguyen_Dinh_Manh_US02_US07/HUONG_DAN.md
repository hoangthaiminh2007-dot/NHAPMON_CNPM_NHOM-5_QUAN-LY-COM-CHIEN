# Hướng dẫn Sprint 1 — Nguyễn Đình Mạnh (`@manhhk6782-wq`)

- **Phạm vi:**
  - **Chặng 1 (`US-02` — 8 SP):** Đặt món nhanh tại bàn (`/orders`: chọn bàn trống, chọn món đang còn hàng, ghi chú, tạm tính live, gửi đơn xuống bếp lưu SQLite).
  - **Chặng 2 (`US-07` — 3 SP):** Quản lý danh sách bàn ăn, sơ đồ trạng thái màu & chuyển bàn (`/orders/tables`).

## Các bước thực hiện
1. Kéo bản mới nhất và tạo nhánh riêng:
   ```bash
   git checkout main
   git pull origin main
   git checkout -b feature/sprint1-order-web
   ```
2. Copy toàn bộ thư mục `src/`, `templates/`, `tests/` trong `sprint1_packages/02_Nguyen_Dinh_Manh_US02_US07/` vào thư mục gốc repo.
3. Chạy kiểm thử (giữ pass toàn bộ 31 tests cũ + 7 tests mới):
   ```bash
   python -m unittest discover -s tests -v
   ```
4. Chạy `python app.py`, mở `http://127.0.0.1:5000/orders` và `/orders/tables` kiểm tra tạo đơn + chuyển bàn.
5. Commit, push nhánh và mở PR nhờ Lê Văn Chương hoặc Hoàng Thái Minh review.
