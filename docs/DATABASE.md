# Tài liệu Thiết kế Cơ sở dữ liệu — Hệ thống Quản lý Quán Cơm Chiên (Nhóm 5)

Tài liệu này mô tả chi tiết cấu trúc **6 bảng dữ liệu SQLite**, khóa chính (`PK`), khóa ngoại (`FK`), ràng buộc toàn vẹn (`UNIQUE`, `NOT NULL`, `CHECK`, `ON DELETE CASCADE`) và dữ liệu mẫu khởi tạo, đồng bộ **100%** với tệp [`src/database/schema.sql`](../src/database/schema.sql) và [`docs/ARCHITECTURE.md`](ARCHITECTURE.md).

> **Lịch sử đóng góp:** Khởi tạo ban đầu tại **PR #13** (`S0-03` — Đặng Tuấn Kiệt) và được chuẩn hóa đồng bộ lại toàn bộ tên bảng/cột theo `src/database/schema.sql` trước khi bước vào **Sprint 1**.

---

## 1. Danh sách 6 bảng dữ liệu chính

Hệ thống bật chế độ kiểm tra khóa ngoại (`PRAGMA foreign_keys = ON;`) với 6 bảng đáp ứng đầy đủ 10 User Stories (`US-01` → `US-10`):

1. **`users`**: Lưu tài khoản nhân sự và vai trò phân quyền (`ADMIN`, `WAITER`, `KITCHEN`, `CASHIER`).
2. **`menu_items`**: Danh sách món cơm chiên và đồ uống, giá bán, danh mục, ảnh minh họa và trạng thái còn/hết món (`available`).
3. **`dining_tables`**: Danh sách bàn ăn, sức chứa và trạng thái phục vụ (`Trống`, `Đang phục vụ`, `Chờ thanh toán`).
4. **`orders`**: Đơn đặt món gắn với từng bàn và nhân viên phục vụ (`OPEN`, `COMPLETED`, `CANCELLED`).
5. **`order_items`**: Chi tiết từng món trong đơn hàng, số lượng, đơn giá tại thời điểm gọi, ghi chú và trạng thái chế biến tại bếp (`Chờ chế biến` → `Đang chế biến` → `Hoàn thành`).
6. **`invoices`**: Hóa đơn đã thanh toán gắn 1–1 với đơn hàng, lưu tạm tính, giảm giá, phụ thu, tổng thanh toán, tiền khách đưa, tiền thừa, phương thức thanh toán và thời điểm thanh toán để thống kê doanh thu.

---

## 2. Tổng hợp Khóa chính (PK), Khóa ngoại (FK) & Mối quan hệ

| Tên bảng | Khóa chính (PK) | Khóa ngoại (FK) | Bảng tham chiếu | Mối quan hệ & Quy tắc toàn vẹn |
| :--- | :--- | :--- | :--- | :--- |
| **`users`** | `id` | *Không có* | — | `1 - N` với `orders` (`waiter_id`) và `1 - N` với `invoices` (`cashier_id`) |
| **`menu_items`** | `item_id` | *Không có* | — | `1 - N` với `order_items` (`menu_item_id`) |
| **`dining_tables`** | `id` | *Không có* | — | `1 - N` với `orders` (`table_id`) |
| **`orders`** | `id` | `table_id`, `waiter_id` | `dining_tables(id)`, `users(id)` | `N - 1` với `dining_tables` & `users`; `1 - N` với `order_items`; `1 - 1` với `invoices` |
| **`order_items`** | `id` | `order_id`, `menu_item_id` | `orders(id)`, `menu_items(item_id)` | `N - 1` với `orders` (**`ON DELETE CASCADE`**) và `N - 1` với `menu_items` |
| **`invoices`** | `id` | `order_id`, `cashier_id` | `orders(id)`, `users(id)` | `1 - 1` với `orders` (`order_id UNIQUE`); `N - 1` với `users` (`cashier_id`) |

---

## 3. Đặc tả chi tiết từng bảng

### 3.1. Bảng `users` (Tài khoản nhân sự)
| Cột | Kiểu SQLite | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Mã định danh người dùng |
| `username` | `TEXT` | `NOT NULL UNIQUE` | Tên đăng nhập duy nhất |
| `password_hash` | `TEXT` | `NOT NULL` | Mật khẩu đã băm (hash) an toàn |
| `full_name` | `TEXT` | `NOT NULL` | Họ tên đầy đủ nhân sự |
| `role` | `TEXT` | `NOT NULL CHECK (role IN ('ADMIN', 'WAITER', 'KITCHEN', 'CASHIER'))` | Vai trò phân quyền |
| `created_at` | `TEXT` | `NOT NULL DEFAULT CURRENT_TIMESTAMP` | Thời điểm tạo tài khoản |

### 3.2. Bảng `menu_items` (Thực đơn món ăn & đồ uống)
| Cột | Kiểu SQLite | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `item_id` | `TEXT` | `PRIMARY KEY` | Mã món ăn (VD: `M01`, `D01`) |
| `name` | `TEXT` | `NOT NULL UNIQUE` | Tên món duy nhất |
| `price` | `REAL` | `NOT NULL CHECK (price > 0)` | Đơn giá bán (VND, phải > 0) |
| `category` | `TEXT` | `NOT NULL` | Danh mục món (`Cơm chiên`, `Đồ uống`...) |
| `image_url` | `TEXT` | `DEFAULT ''` | Đường dẫn ảnh minh họa |
| `available` | `INTEGER` | `NOT NULL DEFAULT 1 CHECK (available IN (0, 1))` | `1`: Còn món, `0`: Hết món |

### 3.3. Bảng `dining_tables` (Danh sách bàn ăn)
| Cột | Kiểu SQLite | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Mã định danh bàn |
| `table_number` | `INTEGER` | `NOT NULL UNIQUE CHECK (table_number > 0)` | Số bàn hiển thị |
| `capacity` | `INTEGER` | `NOT NULL DEFAULT 4 CHECK (capacity > 0)` | Sức chứa (số ghế) |
| `status` | `TEXT` | `NOT NULL DEFAULT 'Trống' CHECK (status IN ('Trống', 'Đang phục vụ', 'Chờ thanh toán'))` | Trạng thái hiện tại của bàn |

### 3.4. Bảng `orders` (Đơn đặt món theo bàn)
| Cột | Kiểu SQLite | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Mã đơn hàng |
| `table_id` | `INTEGER` | `NOT NULL`, `FK → dining_tables(id)` | Bàn ăn gắn với đơn hàng |
| `waiter_id` | `INTEGER` | `FK → users(id)` *(nullable cho Sprint 1 trước khi có US-06)* | Nhân viên phục vụ tạo đơn |
| `status` | `TEXT` | `NOT NULL DEFAULT 'OPEN' CHECK (status IN ('OPEN', 'COMPLETED', 'CANCELLED'))` | Trạng thái tổng thể của đơn |
| `created_at` | `TEXT` | `NOT NULL DEFAULT CURRENT_TIMESTAMP` | Thời điểm tạo đơn |

### 3.5. Bảng `order_items` (Chi tiết từng món trong đơn hàng)
| Cột | Kiểu SQLite | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Mã dòng chi tiết món |
| `order_id` | `INTEGER` | `NOT NULL`, `FK → orders(id) ON DELETE CASCADE` | Đơn hàng chứa món này |
| `menu_item_id` | `TEXT` | `NOT NULL`, `FK → menu_items(item_id)` | Món ăn được gọi |
| `quantity` | `INTEGER` | `NOT NULL CHECK (quantity > 0)` | Số lượng đặt |
| `unit_price` | `REAL` | `NOT NULL CHECK (unit_price > 0)` | Đơn giá chốt tại thời điểm gọi |
| `note` | `TEXT` | `DEFAULT ''` | Ghi chú chế biến (ít cay, thêm trứng...) |
| `kitchen_status` | `TEXT` | `NOT NULL DEFAULT 'Chờ chế biến' CHECK (kitchen_status IN ('Chờ chế biến', 'Đang chế biến', 'Hoàn thành'))` | Trạng thái xử lý tại màn hình bếp |

### 3.6. Bảng `invoices` (Hóa đơn thanh toán)
| Cột | Kiểu SQLite | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Mã hóa đơn |
| `order_id` | `INTEGER` | `NOT NULL UNIQUE`, `FK → orders(id)` | Mỗi đơn chỉ xuất tối đa 1 hóa đơn |
| `cashier_id` | `INTEGER` | `FK → users(id)` *(nullable cho Sprint 1 trước khi có US-06)* | Thu ngân thực hiện thanh toán |
| `subtotal` | `REAL` | `NOT NULL CHECK (subtotal >= 0)` | Tạm tính trước giảm giá/phụ thu |
| `discount` | `REAL` | `NOT NULL DEFAULT 0 CHECK (discount >= 0)` | Số tiền giảm giá |
| `surcharge` | `REAL` | `NOT NULL DEFAULT 0 CHECK (surcharge >= 0)` | Khoản phụ thu (hộp mang về, topping...) |
| `total_amount` | `REAL` | `NOT NULL CHECK (total_amount >= 0)` | Tổng tiền khách cần thanh toán |
| `amount_received` | `REAL` | `NOT NULL CHECK (amount_received >= 0)` | Số tiền khách đưa |
| `change_amount` | `REAL` | `NOT NULL DEFAULT 0 CHECK (change_amount >= 0)` | Tiền thừa trả lại khách |
| `payment_method` | `TEXT` | `NOT NULL DEFAULT 'Tiền mặt' CHECK (payment_method IN ('Tiền mặt', 'Chuyển khoản'))` | Phương thức thanh toán |
| `paid_at` | `TEXT` | `NOT NULL DEFAULT CURRENT_TIMESTAMP` | Thời điểm thanh toán (dùng cho báo cáo doanh thu) |

---

## 4. Dữ liệu mẫu khởi tạo mặc định (`schema.sql`)

Khi chạy `python app.py` hoặc `init_db()`, hệ thống tự động nạp dữ liệu mẫu idempotent (`INSERT OR IGNORE`):
- **`dining_tables`:** 6 bàn ăn (`Bàn 1`–`Bàn 4`: 4 ghế; `Bàn 5`–`Bàn 6`: 6 ghế; trạng thái `Trống`).
- **`menu_items`:** 4 món mẫu (`M01` Cơm chiên Dương Châu – 35.000đ, `M02` Cơm chiên hải sản – 45.000đ, `M03` Cơm chiên bò trứng – 48.000đ, `D01` Trà đá – 5.000đ).

---

## 5. Sơ đồ Quan hệ Thực thể (ERD)

Sơ đồ ERD trực quan được lưu tại [`docs/diagrams/erd.png`](diagrams/erd.png) (có thể sinh lại bất cứ lúc nào bằng lệnh `python make_erd.py`):

![Sơ đồ ERD Hệ thống Quản lý Quán Cơm Chiên - Nhóm 5](diagrams/erd.png)
