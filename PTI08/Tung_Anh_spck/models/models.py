import os
import sys
from data import data_io
from datetime import datetime


class MedicineItem:
    """Đối tượng đại diện cho một loại thuốc"""

    def __init__(self, medicine_id, tenthuoc, nhomdieutri, hansudung,
                 dongia=0, khocon=0, image=None, mota=""):
        self.id = medicine_id
        self.tenthuoc = tenthuoc
        self.nhomdieutri = nhomdieutri
        self.hansudung = hansudung
        self.dongia = float(dongia) if dongia else 0
        self.khocon = int(khocon) if khocon else 0
        self.image = image
        self.mota = mota

    def update(self, new_data: dict):
        """Cập nhật thuộc tính từ dict, chỉ cập nhật khi giá trị mới có nội dung"""
        for attribute, value in new_data.items():
            if value is not None and value != "":
                setattr(self, attribute, value)

    def to_dict(self) -> dict:
        """Chuyển đối tượng thành dict để lưu JSON"""
        return {
            "id": self.id,
            "tenthuoc": self.tenthuoc,
            "nhomdieutri": self.nhomdieutri,
            "hansudung": self.hansudung,
            "dongia": self.dongia,
            "khocon": self.khocon,
            "image": self.image,
            "mota": self.mota
        }


class MedicineDatabase:
    """Quản lý danh sách thuốc - CRUD + Search + Sort"""

    def __init__(self):
        self.medicine_list = list()          # Danh sách đối tượng MedicineItem
        self.medicine_dict_data = data_io.load_json_data()  # Dữ liệu thô (dict)

    # ===========================
    # Chuyển đổi dữ liệu
    # ===========================

    def load_data(self):
        """Chuyển dict -> đối tượng MedicineItem (khi khởi tạo)"""
        self.medicine_list.clear()
        for item_dict in self.medicine_dict_data:
            item = MedicineItem(
                medicine_id=item_dict.get("id", 0),
                tenthuoc=item_dict.get("tenthuoc", ""),
                nhomdieutri=item_dict.get("nhomdieutri", ""),
                hansudung=item_dict.get("hansudung", ""),
                dongia=item_dict.get("dongia", 0),
                khocon=item_dict.get("khocon", 0),
                image=item_dict.get("image", None),
                mota=item_dict.get("mota", "")
            )
            self.medicine_list.append(item)

    def items_to_data(self):
        """Chuyển đối tượng -> dict (khi lưu)"""
        self.medicine_dict_data = [item.to_dict() for item in self.medicine_list]

    def save(self):
        """Chuyển đổi và ghi dữ liệu vào file JSON"""
        self.items_to_data()
        data_io.write_json_data(self.medicine_dict_data)

    # ===========================
    # CRUD
    # ===========================

    def add_item(self, medicine_dict: dict):
        """Thêm thuốc mới"""
        # Tự động tạo ID
        if self.medicine_list:
            new_id = max(item.id for item in self.medicine_list) + 1
        else:
            new_id = 1

        new_item = MedicineItem(
            medicine_id=new_id,
            tenthuoc=medicine_dict.get("tenthuoc", ""),
            nhomdieutri=medicine_dict.get("nhomdieutri", ""),
            hansudung=medicine_dict.get("hansudung", ""),
            dongia=medicine_dict.get("dongia", 0),
            khocon=medicine_dict.get("khocon", 0),
            image=medicine_dict.get("image", None),
            mota=medicine_dict.get("mota", "")
        )
        self.medicine_list.append(new_item)
        self.save()
        return new_item

    def edit_item(self, tenthuoc: str, new_dict: dict):
        """Sửa thuốc theo tên"""
        item = self.get_first_item_by_name(tenthuoc)
        if item:
            item.update(new_dict)
            self.save()
            return True
        return False

    def edit_item_by_id(self, item_id: int, new_dict: dict):
        """Sửa thuốc theo ID"""
        item = self.get_item_by_id(item_id)
        if item:
            item.update(new_dict)
            self.save()
            return True
        return False

    def delete_item(self, tenthuoc: str):
        """Xóa thuốc theo tên"""
        item = self.get_first_item_by_name(tenthuoc)
        if item:
            self.medicine_list.remove(item)
            self.save()
            return True
        return False

    def delete_item_by_id(self, item_id: int):
        """Xóa thuốc theo ID"""
        item = self.get_item_by_id(item_id)
        if item:
            self.medicine_list.remove(item)
            self.save()
            return True
        return False

    # ===========================
    # Tìm kiếm
    # ===========================

    def get_first_item_by_name(self, tenthuoc: str):
        """Tìm 1 thuốc theo tên (không phân biệt hoa thường)"""
        for item in self.medicine_list:
            if item.tenthuoc.lower() == tenthuoc.lower():
                return item
        return None

    def get_item_by_id(self, item_id: int):
        """Tìm 1 thuốc theo ID"""
        for item in self.medicine_list:
            if item.id == item_id:
                return item
        return None

    def search_by_name(self, keyword: str) -> list:
        """Tìm kiếm thuốc theo tên (chứa keyword)"""
        result = []
        for item in self.medicine_list:
            if keyword.lower() in item.tenthuoc.lower():
                result.append(item)
        return result

    def search_by_group(self, keyword: str) -> list:
        """Tìm kiếm thuốc theo nhóm điều trị"""
        result = []
        for item in self.medicine_list:
            if keyword.lower() in item.nhomdieutri.lower():
                result.append(item)
        return result

    # ===========================
    # Sắp xếp
    # ===========================

    def sort_by_name(self):
        """Sắp xếp theo tên A-Z"""
        self.medicine_list.sort(key=lambda x: x.tenthuoc.lower())

    def sort_by_price(self, reverse=False):
        """Sắp xếp theo giá"""
        self.medicine_list.sort(key=lambda x: x.dongia, reverse=reverse)

    def sort_by_expiry(self):
        """Sắp xếp theo hạn sử dụng"""
        self.medicine_list.sort(
            key=lambda x: datetime.strptime(x.hansudung, "%d/%m/%Y")
        )

    def sort_by_stock(self, reverse=False):
        """Sắp xếp theo số lượng tồn kho"""
        self.medicine_list.sort(key=lambda x: x.khocon, reverse=reverse)

    # ===========================
    # Tiện ích
    # ===========================

    def get_name_list(self) -> list[str]:
        """Lấy danh sách tên thuốc"""
        return [item.tenthuoc for item in self.medicine_list]

    def get_total_items(self) -> int:
        """Tổng số loại thuốc"""
        return len(self.medicine_list)

    def get_total_stock(self) -> int:
        """Tổng số lượng tồn kho"""
        return sum(item.khocon for item in self.medicine_list)

    def get_low_stock_items(self, threshold=20) -> list:
        """Lấy danh sách thuốc sắp hết hàng"""
        return [item for item in self.medicine_list if item.khocon <= threshold]

    def get_expiring_soon(self, days=90) -> list:
        """Lấy danh sách thuốc sắp hết hạn"""
        result = []
        now = datetime.now()
        for item in self.medicine_list:
            try:
                expiry = datetime.strptime(item.hansudung, "%d/%m/%Y")
                if 0 <= (expiry - now).days <= days:
                    result.append(item)
            except ValueError:
                continue
        return result
