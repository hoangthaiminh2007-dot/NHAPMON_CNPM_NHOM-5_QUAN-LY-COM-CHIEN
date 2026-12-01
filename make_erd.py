"""Tạo sơ đồ ERD trực quan (docs/diagrams/erd.png) đồng bộ 100% với src/database/schema.sql.

Script được nâng cấp từ bản khởi tạo ở PR #13 (S0-03 — Đặng Tuấn Kiệt),
sử dụng Pillow để vẽ 6 bảng SQLite thực tế kèm đầy đủ cột, kiểu dữ liệu,
ràng buộc PK/FK/UK và các đường quan hệ bản số (1:1, 1:N).
"""

from __future__ import annotations

import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


# Cấu hình kích thước & bảng màu
WIDTH = 2400
HEIGHT = 1420

BG_COLOR = "#F8FAFC"
CARD_BG = "#FFFFFF"
CARD_BORDER = "#CBD5E1"
CARD_SHADOW = "#E2E8F0"
ROW_ALT_BG = "#F8FAFC"
ROW_DIVIDER = "#E2E8F0"

TITLE_COLOR = "#0F172A"
SUBTITLE_COLOR = "#475569"
TEXT_PRIMARY = "#0F172A"
TEXT_TYPE = "#64748B"

LINE_COLOR = "#334155"
LINE_ACCENT = "#0284C7"
PILL_BG = "#EFF6FF"
PILL_BORDER = "#93C5FD"
PILL_TEXT = "#1E3A8A"

BADGE_STYLES = {
    "PK": ("#FEF3C7", "#D97706", "#92400E"),
    "FK": ("#DBEAFE", "#2563EB", "#1E40AF"),
    "UK": ("#F3E8FF", "#9333EA", "#6B21A8"),
}

HEADER_COLORS = {
    "USERS": "#1E3A8A",
    "DINING_TABLES": "#0F766E",
    "MENU_ITEMS": "#B45309",
    "INVOICES": "#6D28D9",
    "ORDERS": "#0369A1",
    "ORDER_ITEMS": "#0E7490",
}

# Định nghĩa 6 bảng khớp 100% với src/database/schema.sql
# Mỗi cột: (tên cột, kiểu & ràng buộc ngắn, danh sách badge)
TABLES = {
    "USERS": {
        "x": 80,
        "y": 175,
        "w": 620,
        "subtitle": "Tài khoản nhân sự",
        "columns": [
            ("id", "INTEGER  AUTOINCREMENT", ["PK"]),
            ("username", "TEXT  NOT NULL", ["UK"]),
            ("password_hash", "TEXT  NOT NULL", []),
            ("full_name", "TEXT  NOT NULL", []),
            ("role", "TEXT  CHECK(ADMIN/WAITER/KITCHEN/CASHIER)", []),
            ("created_at", "TEXT  DEFAULT CURRENT_TIMESTAMP", []),
        ],
    },
    "DINING_TABLES": {
        "x": 890,
        "y": 175,
        "w": 620,
        "subtitle": "Danh sách bàn ăn",
        "columns": [
            ("id", "INTEGER  AUTOINCREMENT", ["PK"]),
            ("table_number", "INTEGER  CHECK(> 0)", ["UK"]),
            ("capacity", "INTEGER  DEFAULT 4  CHECK(> 0)", []),
            ("status", "TEXT  CHECK(Trống/Đang phục vụ/...)", []),
        ],
    },
    "MENU_ITEMS": {
        "x": 1700,
        "y": 175,
        "w": 620,
        "subtitle": "Thực đơn món ăn & đồ uống",
        "columns": [
            ("item_id", "TEXT  NOT NULL", ["PK"]),
            ("name", "TEXT  NOT NULL", ["UK"]),
            ("price", "REAL  NOT NULL  CHECK(> 0)", []),
            ("category", "TEXT  NOT NULL", []),
            ("image_url", "TEXT  DEFAULT ''", []),
            ("available", "INTEGER  DEFAULT 1  CHECK(0 | 1)", []),
        ],
    },
    "INVOICES": {
        "x": 80,
        "y": 690,
        "w": 620,
        "subtitle": "Hóa đơn thanh toán",
        "columns": [
            ("id", "INTEGER  AUTOINCREMENT", ["PK"]),
            ("order_id", "INTEGER  → orders.id", ["FK", "UK"]),
            ("cashier_id", "INTEGER  → users.id", ["FK"]),
            ("subtotal", "REAL  NOT NULL  CHECK(>= 0)", []),
            ("discount", "REAL  DEFAULT 0  CHECK(>= 0)", []),
            ("surcharge", "REAL  DEFAULT 0  CHECK(>= 0)", []),
            ("total_amount", "REAL  NOT NULL  CHECK(>= 0)", []),
            ("amount_received", "REAL  NOT NULL  CHECK(>= 0)", []),
            ("change_amount", "REAL  DEFAULT 0  CHECK(>= 0)", []),
            ("payment_method", "TEXT  CHECK(Tiền mặt | Chuyển khoản)", []),
            ("paid_at", "TEXT  DEFAULT CURRENT_TIMESTAMP", []),
        ],
    },
    "ORDERS": {
        "x": 890,
        "y": 690,
        "w": 620,
        "subtitle": "Đơn đặt món theo bàn",
        "columns": [
            ("id", "INTEGER  AUTOINCREMENT", ["PK"]),
            ("table_id", "INTEGER  NOT NULL  → dining_tables.id", ["FK"]),
            ("waiter_id", "INTEGER  → users.id", ["FK"]),
            ("status", "TEXT  CHECK(OPEN/COMPLETED/CANCELLED)", []),
            ("created_at", "TEXT  DEFAULT CURRENT_TIMESTAMP", []),
        ],
    },
    "ORDER_ITEMS": {
        "x": 1700,
        "y": 690,
        "w": 620,
        "subtitle": "Chi tiết từng món trong đơn",
        "columns": [
            ("id", "INTEGER  AUTOINCREMENT", ["PK"]),
            ("order_id", "INTEGER  → orders.id (CASCADE)", ["FK"]),
            ("menu_item_id", "TEXT  → menu_items.item_id", ["FK"]),
            ("quantity", "INTEGER  NOT NULL  CHECK(> 0)", []),
            ("unit_price", "REAL  NOT NULL  CHECK(> 0)", []),
            ("note", "TEXT  DEFAULT ''", []),
            ("kitchen_status", "TEXT  CHECK(Chờ/Đang/Hoàn thành)", []),
        ],
    },
}

HEADER_H = 56
ROW_H = 42
PAD_BOTTOM = 14


def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def get_fonts() -> dict[str, ImageFont.FreeTypeFont | ImageFont.ImageFont]:
    win_fonts = Path(r"C:\Windows\Fonts")
    dejavu_dir = Path("/usr/share/fonts/truetype/dejavu")

    sans_bold = [
        str(win_fonts / "segoeuib.ttf"),
        str(win_fonts / "arialbd.ttf"),
        str(dejavu_dir / "DejaVuSans-Bold.ttf"),
    ]
    sans_reg = [
        str(win_fonts / "segoeui.ttf"),
        str(win_fonts / "arial.ttf"),
        str(dejavu_dir / "DejaVuSans.ttf"),
    ]
    mono_bold = [
        str(win_fonts / "consolab.ttf"),
        str(dejavu_dir / "DejaVuSansMono-Bold.ttf"),
    ]
    mono_reg = [
        str(win_fonts / "consola.ttf"),
        str(dejavu_dir / "DejaVuSansMono.ttf"),
    ]

    return {
        "title": load_font(sans_bold, 38),
        "subtitle": load_font(sans_reg, 21),
        "table_title": load_font(sans_bold, 22),
        "table_sub": load_font(sans_reg, 16),
        "col_name": load_font(mono_bold, 18),
        "col_type": load_font(sans_reg, 15),
        "badge": load_font(sans_bold, 13),
        "rel": load_font(sans_bold, 15),
        "legend": load_font(sans_reg, 17),
        "legend_bold": load_font(sans_bold, 17),
    }


def table_height(table_name: str) -> int:
    return HEADER_H + len(TABLES[table_name]["columns"]) * ROW_H + PAD_BOTTOM


def draw_badge(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    label: str,
    font: ImageFont.ImageFont,
) -> int:
    fill, border, text_color = BADGE_STYLES[label]
    bbox = draw.textbbox((0, 0), label, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    bw = tw + 14
    bh = 22
    draw.rounded_rectangle(
        [x, y, x + bw, y + bh],
        radius=5,
        fill=fill,
        outline=border,
        width=1,
    )
    draw.text((x + 7, y + (bh - th) // 2 - 2), label, fill=text_color, font=font)
    return bw


def draw_table_card(
    draw: ImageDraw.ImageDraw,
    name: str,
    spec: dict,
    fonts: dict,
) -> tuple[int, int, int, int]:
    x, y, w = spec["x"], spec["y"], spec["w"]
    h = table_height(name)

    # Đổ bóng nhẹ
    draw.rounded_rectangle(
        [x + 6, y + 6, x + w + 6, y + h + 6],
        radius=14,
        fill=CARD_SHADOW,
    )
    # Khung thẻ
    draw.rounded_rectangle(
        [x, y, x + w, y + h],
        radius=14,
        fill=CARD_BG,
        outline=CARD_BORDER,
        width=2,
    )

    # Header bảng
    header_color = HEADER_COLORS[name]
    draw.rounded_rectangle(
        [x, y, x + w, y + HEADER_H],
        radius=14,
        fill=header_color,
    )
    # Vuông góc cạnh dưới của header
    draw.rectangle([x, y + HEADER_H - 14, x + w, y + HEADER_H], fill=header_color)

    draw.text((x + 20, y + 14), name, fill="#FFFFFF", font=fonts["table_title"])
    sub_bbox = draw.textbbox((0, 0), spec["subtitle"], font=fonts["table_sub"])
    sub_w = sub_bbox[2] - sub_bbox[0]
    draw.text(
        (x + w - sub_w - 20, y + 18),
        spec["subtitle"],
        fill="#E2E8F0",
        font=fonts["table_sub"],
    )

    # Các dòng cột
    cur_y = y + HEADER_H
    for idx, (col_name, col_type, badges) in enumerate(spec["columns"]):
        if idx % 2 == 1:
            draw.rectangle([x + 2, cur_y, x + w - 2, cur_y + ROW_H], fill=ROW_ALT_BG)
        if idx > 0:
            draw.line([x + 12, cur_y, x + w - 12, cur_y], fill=ROW_DIVIDER, width=1)

        # Vẽ badges (PK / FK / UK) cố định vùng trái 92px
        bx = x + 16
        for badge in badges:
            bw = draw_badge(draw, bx, cur_y + 10, badge, fonts["badge"])
            bx += bw + 6

        # Tên cột
        name_x = x + 110
        draw.text((name_x, cur_y + 11), col_name, fill=TEXT_PRIMARY, font=fonts["col_name"])

        # Kiểu dữ liệu & ràng buộc căn phải
        type_bbox = draw.textbbox((0, 0), col_type, font=fonts["col_type"])
        type_w = type_bbox[2] - type_bbox[0]
        draw.text(
            (x + w - type_w - 16, cur_y + 13),
            col_type,
            fill=TEXT_TYPE,
            font=fonts["col_type"],
        )
        cur_y += ROW_H

    # Viền ngoài đè lên để sắc nét
    draw.rounded_rectangle(
        [x, y, x + w, y + h],
        radius=14,
        outline=header_color,
        width=2,
    )
    return (x, y, x + w, y + h)


def draw_one_marker(draw: ImageDraw.ImageDraw, x: int, y: int, direction: str) -> None:
    """Vẽ ký hiệu bản số '1' (gạch vuông góc) cách biên bảng 12px."""
    if direction == "down":
        draw.line([x - 10, y + 12, x + 10, y + 12], fill=LINE_COLOR, width=3)
    elif direction == "up":
        draw.line([x - 10, y - 12, x + 10, y - 12], fill=LINE_COLOR, width=3)
    elif direction == "right":
        draw.line([x + 12, y - 10, x + 12, y + 10], fill=LINE_COLOR, width=3)
    elif direction == "left":
        draw.line([x - 12, y - 10, x - 12, y + 10], fill=LINE_COLOR, width=3)


def draw_many_marker(draw: ImageDraw.ImageDraw, x: int, y: int, direction: str) -> None:
    """Vẽ ký hiệu chân quạ (Crow's Foot - N) chạm vào biên bảng."""
    if direction == "down":  # mũi đi xuống chạm cạnh trên bảng tại (x, y)
        draw.line([x, y - 18, x - 12, y], fill=LINE_COLOR, width=3)
        draw.line([x, y - 18, x + 12, y], fill=LINE_COLOR, width=3)
        draw.line([x - 10, y - 18, x + 10, y - 18], fill=LINE_COLOR, width=2)
    elif direction == "right":  # mũi đi sang phải chạm cạnh trái bảng tại (x, y)
        draw.line([x - 18, y, x, y - 12], fill=LINE_COLOR, width=3)
        draw.line([x - 18, y, x, y + 12], fill=LINE_COLOR, width=3)
        draw.line([x - 18, y - 10, x - 18, y + 10], fill=LINE_COLOR, width=2)


def draw_label_pill(
    draw: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    text: str,
    font: ImageFont.ImageFont,
) -> None:
    lines = text.split("\n")
    widths = []
    heights = []
    for line in lines:
        bb = draw.textbbox((0, 0), line, font=font)
        widths.append(bb[2] - bb[0])
        heights.append(bb[3] - bb[1])

    line_gap = 4
    pad_x = 12
    pad_y = 7
    total_w = max(widths) + pad_x * 2
    total_h = sum(heights) + line_gap * (len(lines) - 1) + pad_y * 2

    x0 = cx - total_w // 2
    y0 = cy - total_h // 2
    draw.rounded_rectangle(
        [x0, y0, x0 + total_w, y0 + total_h],
        radius=10,
        fill=PILL_BG,
        outline=PILL_BORDER,
        width=2,
    )

    cur_y = y0 + pad_y
    for line, lw, lh in zip(lines, widths, heights):
        draw.text((cx - lw // 2, cur_y - 2), line, fill=PILL_TEXT, font=font)
        cur_y += lh + line_gap


def draw_relationships(
    draw: ImageDraw.ImageDraw,
    boxes: dict[str, tuple[int, int, int, int]],
    fonts: dict,
) -> None:
    u_x0, u_y0, u_x1, u_y1 = boxes["USERS"]
    t_x0, t_y0, t_x1, t_y1 = boxes["DINING_TABLES"]
    m_x0, m_y0, m_x1, m_y1 = boxes["MENU_ITEMS"]
    i_x0, i_y0, i_x1, i_y1 = boxes["INVOICES"]
    o_x0, o_y0, o_x1, o_y1 = boxes["ORDERS"]
    oi_x0, oi_y0, oi_x1, oi_y1 = boxes["ORDER_ITEMS"]

    # 1. USERS (1) ---> INVOICES (0..N) qua cashier_id
    x1 = u_x0 + 180
    draw.line([(x1, u_y1), (x1, i_y0)], fill=LINE_COLOR, width=3)
    draw_one_marker(draw, x1, u_y1, "down")
    draw_many_marker(draw, x1, i_y0, "down")
    draw_label_pill(draw, x1, (u_y1 + i_y0) // 2, "1 : N\nthu ngân lập (cashier_id)", fonts["rel"])

    # 2. USERS (1) ---> ORDERS (0..N) qua waiter_id (đường gấp khúc giữa 2 hàng)
    ux_start = u_x1 - 110
    ox_end = o_x0 + 130
    mid_y = (u_y1 + o_y0) // 2
    draw.line(
        [(ux_start, u_y1), (ux_start, mid_y), (ox_end, mid_y), (ox_end, o_y0)],
        fill=LINE_COLOR,
        width=3,
    )
    draw_one_marker(draw, ux_start, u_y1, "down")
    draw_many_marker(draw, ox_end, o_y0, "down")
    draw_label_pill(draw, (ux_start + ox_end) // 2, mid_y, "1 : N  tạo đơn (waiter_id)", fonts["rel"])

    # 3. DINING_TABLES (1) ---> ORDERS (0..N) qua table_id
    x3 = t_x0 + 380
    draw.line([(x3, t_y1), (x3, o_y0)], fill=LINE_COLOR, width=3)
    draw_one_marker(draw, x3, t_y1, "down")
    draw_many_marker(draw, x3, o_y0, "down")
    draw_label_pill(draw, x3, (t_y1 + o_y0) // 2 - 22, "1 : N\nphục vụ (table_id)", fonts["rel"])

    # 4. ORDERS (1) ---> INVOICES (0..1) qua order_id (UNIQUE)
    y4 = o_y0 + 142
    draw.line([(o_x0, y4), (i_x1, y4)], fill=LINE_ACCENT, width=3)
    draw_one_marker(draw, o_x0, y4, "left")
    draw_one_marker(draw, i_x1, y4, "right")
    draw_label_pill(draw, (i_x1 + o_x0) // 2, y4 - 48, "1 : 1\nthanh toán\n(order_id UK)", fonts["rel"])

    # 5. ORDERS (1) ---> ORDER_ITEMS (1..N) qua order_id (ON DELETE CASCADE)
    y5 = o_y0 + 142
    draw.line([(o_x1, y5), (oi_x0, y5)], fill=LINE_COLOR, width=3)
    draw_one_marker(draw, o_x1, y5, "right")
    draw_many_marker(draw, oi_x0, y5, "right")
    draw_label_pill(draw, (o_x1 + oi_x0) // 2, y5 - 48, "1 : N\nbao gồm\n(CASCADE)", fonts["rel"])

    # 6. MENU_ITEMS (1) ---> ORDER_ITEMS (0..N) qua menu_item_id
    x6 = (m_x0 + m_x1) // 2
    draw.line([(x6, m_y1), (x6, oi_y0)], fill=LINE_COLOR, width=3)
    draw_one_marker(draw, x6, m_y1, "down")
    draw_many_marker(draw, x6, oi_y0, "down")
    draw_label_pill(draw, x6, (m_y1 + oi_y0) // 2, "1 : N\nđược gọi (menu_item_id)", fonts["rel"])


def draw_legend(draw: ImageDraw.ImageDraw, fonts: dict) -> None:
    lx0, ly0, lx1, ly1 = 80, 1285, WIDTH - 80, 1375
    draw.rounded_rectangle(
        [lx0, ly0, lx1, ly1],
        radius=12,
        fill="#FFFFFF",
        outline=CARD_BORDER,
        width=2,
    )

    cx = lx0 + 28
    cy = ly0 + 34
    draw.text((cx, cy - 2), "Chú giải:", fill=TITLE_COLOR, font=fonts["legend_bold"])
    cx += 105

    for code, desc in [
        ("PK", "Khóa chính (Primary Key)"),
        ("FK", "Khóa ngoại (Foreign Key)"),
        ("UK", "Duy nhất (UNIQUE)"),
    ]:
        bw = draw_badge(draw, cx, cy, code, fonts["badge"])
        cx += bw + 10
        draw.text((cx, cy - 1), desc, fill=SUBTITLE_COLOR, font=fonts["legend"])
        bb = draw.textbbox((0, 0), desc, font=fonts["legend"])
        cx += (bb[2] - bb[0]) + 42

    # Ghi chú quan hệ
    note = "Quan hệ:  1 — 1 (Một - Một, UNIQUE)   |   1 —< N (Một - Nhiều)   |   Nguồn chuẩn: src/database/schema.sql"
    draw.text((cx, cy - 1), note, fill=SUBTITLE_COLOR, font=fonts["legend"])


def generate_erd(output_path: str = "docs/diagrams/erd.png") -> Path:
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    img = Image.new("RGB", (WIDTH, HEIGHT), BG_COLOR)
    draw = ImageDraw.Draw(img)
    fonts = get_fonts()

    # Thanh tiêu đề trên cùng
    title = "SƠ ĐỒ QUAN HỆ THỰC THỂ (ERD) — HỆ THỐNG QUẢN LÝ QUÁN CƠM CHIÊN (NHÓM 5)"
    subtitle = "Đồng bộ 100% với src/database/schema.sql & docs/ARCHITECTURE.md  •  SQLite 6 bảng  •  PRAGMA foreign_keys = ON"
    t_bb = draw.textbbox((0, 0), title, font=fonts["title"])
    s_bb = draw.textbbox((0, 0), subtitle, font=fonts["subtitle"])
    draw.text(((WIDTH - (t_bb[2] - t_bb[0])) // 2, 34), title, fill=TITLE_COLOR, font=fonts["title"])
    draw.text(((WIDTH - (s_bb[2] - s_bb[0])) // 2, 92), subtitle, fill=SUBTITLE_COLOR, font=fonts["subtitle"])
    draw.line([(80, 140), (WIDTH - 80, 140)], fill=CARD_BORDER, width=2)

    # Vẽ 6 bảng và lấy tọa độ khung
    boxes: dict[str, tuple[int, int, int, int]] = {}
    for table_name, spec in TABLES.items():
        boxes[table_name] = draw_table_card(draw, table_name, spec, fonts)

    # Vẽ 6 đường quan hệ
    draw_relationships(draw, boxes, fonts)

    # Vẽ thanh chú giải dưới cùng
    draw_legend(draw, fonts)

    img.save(out, format="PNG")
    return out


if __name__ == "__main__":
    saved = generate_erd()
    print(f"Đã tạo thành công sơ đồ ERD chuẩn 6 bảng tại: {saved}")
