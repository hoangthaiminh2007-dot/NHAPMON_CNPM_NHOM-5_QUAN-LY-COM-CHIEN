# Hướng dẫn Sprint 1 — Đào Hữu Thiện (`@tdaohuu4-glitch`)

- **Phạm vi:**
  - **Chặng 1 (`US-04` — 5 SP):** Thanh toán đơn hàng & xuất hóa đơn (`/billing`, `/billing/receipt/<id>`: tính tổng tiền từ `order_items`, Tiền mặt tự tính tiền thừa / Chuyển khoản, lưu `invoices`, cập nhật đơn `COMPLETED` và trả bàn `Trống`, chặn đơn rỗng hoặc thiếu tiền).
  - **Chặng 2 (`US-09` — 3 SP):** Giảm giá (`%` 0–100% hoặc số tiền cố định VND, không để tổng < 0) và phụ thu (hộp mang về, topping) hiển thị chi tiết trên hóa đơn in.

## Các bước thực hiện
1. Kéo bản mới nhất và tạo nhánh riêng:
   ```bash
   git checkout main
   git pull origin main
   git checkout -b feature/sprint1-billing-web
   ```
2. Copy toàn bộ thư mục `src/`, `templates/`, `tests/` trong `sprint1_packages/04_Dao_Huu_Thien_US04_US09/` vào thư mục gốc repo.
3. Chạy kiểm thử (giữ pass toàn bộ 31 tests cũ + 5 tests mới):
   ```bash
   python -m unittest discover -s tests -v
   ```
4. Chạy `python app.py`, kiểm tra `http://127.0.0.1:5000/billing` và trang in hóa đơn `/billing/receipt/1`.
5. Commit, push nhánh và mở PR nhờ Đặng Tuấn Kiệt review.
