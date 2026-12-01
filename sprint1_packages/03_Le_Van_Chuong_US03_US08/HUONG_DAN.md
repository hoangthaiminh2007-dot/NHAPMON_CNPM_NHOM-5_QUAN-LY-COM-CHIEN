# Hướng dẫn Sprint 1 — Lê Văn Chương (`@chuonglevan186-prog`)

- **Phạm vi:**
  - **Chặng 1 (`US-03` — 5 SP):** Màn hình Bếp (`/kitchen`: danh sách phiếu FIFO từ SQLite, lọc trạng thái, chuyển 1 chiều `Chờ chế biến` → `Đang chế biến` → `Hoàn thành`, chặn nhảy cóc).
  - **Chặng 2 (`US-08` — 5 SP):** Gọi thêm hoặc hủy món trong đơn đang mở (`/kitchen/manage-orders`: chỉ cho hủy khi còn `Chờ chế biến`, khóa hủy khi đã nấu/hoàn thành, tự cập nhật tạm tính).

## Các bước thực hiện
1. Kéo bản mới nhất và tạo nhánh riêng:
   ```bash
   git checkout main
   git pull origin main
   git checkout -b feature/sprint1-kitchen-web
   ```
2. Copy toàn bộ thư mục `src/`, `templates/`, `tests/` từ `sprint1_packages/03_Le_Van_Chuong_US03_US08/` vào thư mục gốc repo.
3. Chạy kiểm thử (giữ pass toàn bộ 31 tests cũ + 7 tests mới):
   ```bash
   python -m unittest discover -s tests -v
   ```
4. Chạy `python app.py`, kiểm tra `http://127.0.0.1:5000/kitchen` và `/kitchen/manage-orders`.
5. Commit, push nhánh và mở PR nhờ Hoàng Thái Minh review.
