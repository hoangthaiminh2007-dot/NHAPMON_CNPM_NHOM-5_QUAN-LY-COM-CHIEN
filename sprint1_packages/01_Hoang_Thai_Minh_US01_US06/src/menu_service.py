"""Module quản lý thực đơn món ăn cho Quán Cơm Chiên (Issue #1 + Sprint 1 US-01)."""

from dataclasses import dataclass
from pathlib import Path
import sqlite3
from typing import Any, Optional, Union

from src.database import get_connection


@dataclass
class MenuItem:
    """Đại diện cho một món ăn hoặc đồ uống trong thực đơn."""

    item_id: str
    name: str
    price: float
    category: str
    available: bool = True
    image_url: str = ""


class MenuService:
    """Quản lý thêm, sửa, xóa, tìm kiếm và trạng thái món ăn (giữ tương thích Chương 4)."""

    def __init__(self) -> None:
        self._items: dict[str, MenuItem] = {}

    @staticmethod
    def _validate_text(value: str, field_name: str) -> str:
        cleaned = value.strip() if isinstance(value, str) else ""
        if not cleaned:
            raise ValueError(f"{field_name} không được để trống")
        return cleaned

    @staticmethod
    def _validate_price(price: float) -> float:
        if isinstance(price, bool) or not isinstance(price, (int, float)) or price <= 0:
            raise ValueError("Giá món phải lớn hơn 0")
        return float(price)

    def _ensure_unique_name(self, name: str, exclude_id: Optional[str] = None) -> None:
        normalized = name.casefold()
        for item in self._items.values():
            if item.item_id != exclude_id and item.name.casefold() == normalized:
                raise ValueError(f"Món '{name}' đã tồn tại trong thực đơn")

    def add_item(
        self,
        item_id: str,
        name: str,
        price: float,
        category: str,
        available: bool = True,
    ) -> MenuItem:
        """Thêm món mới vào thực đơn sau khi kiểm tra hợp lệ và không trùng lặp."""
        clean_id = self._validate_text(item_id, "Mã món")
        clean_name = self._validate_text(name, "Tên món")
        clean_category = self._validate_text(category, "Danh mục")
        valid_price = self._validate_price(price)

        if clean_id in self._items:
            raise ValueError(f"Mã món '{clean_id}' đã tồn tại")
        self._ensure_unique_name(clean_name)

        item = MenuItem(
            item_id=clean_id,
            name=clean_name,
            price=valid_price,
            category=clean_category,
            available=available,
        )
        self._items[clean_id] = item
        return item

    def get_item(self, item_id: str) -> MenuItem:
        """Lấy thông tin chi tiết của một món theo mã món."""
        if item_id not in self._items:
            raise KeyError(f"Không tìm thấy món có mã '{item_id}'")
        return self._items[item_id]

    def update_item(
        self,
        item_id: str,
        name: Optional[str] = None,
        price: Optional[float] = None,
        category: Optional[str] = None,
        available: Optional[bool] = None,
    ) -> MenuItem:
        """Cập nhật thông tin món ăn đang có trong thực đơn."""
        item = self.get_item(item_id)

        if name is not None:
            clean_name = self._validate_text(name, "Tên món")
            self._ensure_unique_name(clean_name, exclude_id=item_id)
            item.name = clean_name
        if price is not None:
            item.price = self._validate_price(price)
        if category is not None:
            item.category = self._validate_text(category, "Danh mục")
        if available is not None:
            item.available = available

        return item

    def set_availability(self, item_id: str, available: bool) -> MenuItem:
        """Cập nhật trạng thái còn món / hết món."""
        return self.update_item(item_id, available=available)

    def delete_item(self, item_id: str) -> MenuItem:
        """Xóa món khỏi thực đơn theo mã món."""
        item = self.get_item(item_id)
        del self._items[item_id]
        return item

    def list_items(
        self, category: Optional[str] = None, only_available: bool = False
    ) -> list[MenuItem]:
        """Trả về danh sách món ăn, hỗ trợ lọc theo danh mục hoặc trạng thái còn món."""
        result = list(self._items.values())
        if category is not None:
            target = category.strip().casefold()
            result = [item for item in result if item.category.casefold() == target]
        if only_available:
            result = [item for item in result if item.available]
        return result


class MenuRepository:
    """Tầng truy xuất SQLite cho bảng menu_items (Sprint 1 — US-01)."""

    def __init__(self, db_path: Union[str, Path]) -> None:
        self.db_path = db_path

    @staticmethod
    def _row_to_item(row: sqlite3.Row) -> MenuItem:
        return MenuItem(
            item_id=row["item_id"],
            name=row["name"],
            price=float(row["price"]),
            category=row["category"],
            image_url=row["image_url"] or "",
            available=bool(row["available"]),
        )

    @staticmethod
    def _parse_price(raw_price: Any) -> float:
        try:
            value = float(raw_price)
        except (TypeError, ValueError) as exc:
            raise ValueError("Giá bán phải là số hợp lệ lớn hơn 0.") from exc
        if value <= 0:
            raise ValueError("Giá bán phải lớn hơn 0.")
        return value

    def list_categories(self) -> list[str]:
        """Lấy danh sách các danh mục món ăn hiện có."""
        conn = get_connection(self.db_path)
        try:
            rows = conn.execute(
                "SELECT DISTINCT category FROM menu_items ORDER BY category ASC;"
            ).fetchall()
            return [row["category"] for row in rows]
        finally:
            conn.close()

    def list_items(
        self,
        category: Optional[str] = None,
        status: Optional[str] = None,
        keyword: Optional[str] = None,
    ) -> list[MenuItem]:
        """Lấy danh sách món ăn kèm bộ lọc danh mục, trạng thái và từ khóa."""
        conditions: list[str] = []
        params: list[Any] = []

        if category and category.strip():
            conditions.append("LOWER(category) = LOWER(?)")
            params.append(category.strip())

        if status == "available":
            conditions.append("available = 1")
        elif status == "unavailable":
            conditions.append("available = 0")

        if keyword and keyword.strip():
            conditions.append("(LOWER(name) LIKE LOWER(?) OR LOWER(item_id) LIKE LOWER(?))")
            pattern = f"%{keyword.strip()}%"
            params.extend([pattern, pattern])

        where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
        sql = f"""
            SELECT item_id, name, price, category, image_url, available
            FROM menu_items
            {where_clause}
            ORDER BY category ASC, item_id ASC;
        """
        conn = get_connection(self.db_path)
        try:
            rows = conn.execute(sql, params).fetchall()
            return [self._row_to_item(row) for row in rows]
        finally:
            conn.close()

    def get_item(self, item_id: str) -> MenuItem:
        """Lấy thông tin một món theo mã món."""
        conn = get_connection(self.db_path)
        try:
            row = conn.execute(
                "SELECT item_id, name, price, category, image_url, available "
                "FROM menu_items WHERE item_id = ?;",
                (item_id.strip(),),
            ).fetchone()
            if row is None:
                raise KeyError(f"Không tìm thấy món có mã '{item_id}'.")
            return self._row_to_item(row)
        finally:
            conn.close()

    def _ensure_unique_name_db(
        self, conn: sqlite3.Connection, name: str, exclude_id: Optional[str] = None
    ) -> None:
        rows = conn.execute("SELECT item_id, name FROM menu_items;").fetchall()
        target = name.casefold()
        for row in rows:
            if row["item_id"] != exclude_id and row["name"].casefold() == target:
                raise ValueError(f"Tên món '{name}' đã tồn tại trong thực đơn.")

    def add_item(
        self,
        item_id: str,
        name: str,
        price: Any,
        category: str,
        image_url: str = "",
        available: bool = True,
    ) -> MenuItem:
        """Thêm món mới vào bảng menu_items."""
        clean_id = MenuService._validate_text(item_id, "Mã món").upper()
        clean_name = MenuService._validate_text(name, "Tên món")
        clean_category = MenuService._validate_text(category, "Danh mục")
        clean_image = image_url.strip() if isinstance(image_url, str) else ""
        valid_price = self._parse_price(price)

        conn = get_connection(self.db_path)
        try:
            existing_id = conn.execute(
                "SELECT 1 FROM menu_items WHERE UPPER(item_id) = ?;", (clean_id,)
            ).fetchone()
            if existing_id is not None:
                raise ValueError(f"Mã món '{clean_id}' đã tồn tại.")

            self._ensure_unique_name_db(conn, clean_name)

            conn.execute(
                """
                INSERT INTO menu_items (item_id, name, price, category, image_url, available)
                VALUES (?, ?, ?, ?, ?, ?);
                """,
                (clean_id, clean_name, valid_price, clean_category, clean_image, 1 if available else 0),
            )
            conn.commit()
            return MenuItem(
                item_id=clean_id,
                name=clean_name,
                price=valid_price,
                category=clean_category,
                image_url=clean_image,
                available=bool(available),
            )
        finally:
            conn.close()

    def update_item(
        self,
        item_id: str,
        name: str,
        price: Any,
        category: str,
        image_url: str = "",
        available: bool = True,
    ) -> MenuItem:
        """Cập nhật thông tin món đang có trong bảng menu_items."""
        clean_id = MenuService._validate_text(item_id, "Mã món")
        clean_name = MenuService._validate_text(name, "Tên món")
        clean_category = MenuService._validate_text(category, "Danh mục")
        clean_image = image_url.strip() if isinstance(image_url, str) else ""
        valid_price = self._parse_price(price)

        conn = get_connection(self.db_path)
        try:
            existing = conn.execute(
                "SELECT item_id FROM menu_items WHERE item_id = ?;", (clean_id,)
            ).fetchone()
            if existing is None:
                raise KeyError(f"Không tìm thấy món có mã '{clean_id}'.")

            self._ensure_unique_name_db(conn, clean_name, exclude_id=clean_id)

            conn.execute(
                """
                UPDATE menu_items
                SET name = ?, price = ?, category = ?, image_url = ?, available = ?
                WHERE item_id = ?;
                """,
                (clean_name, valid_price, clean_category, clean_image, 1 if available else 0, clean_id),
            )
            conn.commit()
            return MenuItem(
                item_id=clean_id,
                name=clean_name,
                price=valid_price,
                category=clean_category,
                image_url=clean_image,
                available=bool(available),
            )
        finally:
            conn.close()

    def toggle_availability(self, item_id: str) -> MenuItem:
        """Đảo nhanh trạng thái Còn món <-> Hết món."""
        item = self.get_item(item_id)
        new_state = not item.available
        conn = get_connection(self.db_path)
        try:
            conn.execute(
                "UPDATE menu_items SET available = ? WHERE item_id = ?;",
                (1 if new_state else 0, item.item_id),
            )
            conn.commit()
            item.available = new_state
            return item
        finally:
            conn.close()

    def delete_item(self, item_id: str) -> MenuItem:
        """Xóa món khỏi thực đơn (chặn nếu món đã phát sinh trong đơn hàng)."""
        item = self.get_item(item_id)
        conn = get_connection(self.db_path)
        try:
            conn.execute("DELETE FROM menu_items WHERE item_id = ?;", (item.item_id,))
            conn.commit()
            return item
        except sqlite3.IntegrityError as exc:
            raise ValueError(
                f"Không thể xóa món '{item.name}' vì đã tồn tại trong đơn hàng. "
                "Hãy chuyển trạng thái sang 'Hết món' thay vì xóa."
            ) from exc
        finally:
            conn.close()
