import os
import random
from data import data_io

# Đường dẫn tuyệt đối tới thư mục gốc dự án
CURRENT_DIR = os.path.dirname(os.path.realpath(__file__))
PROJECT_DIR = os.path.dirname(CURRENT_DIR)
DATA_PATH = os.path.join(PROJECT_DIR, "data", "haisan.json")


class HaiSanItem:
    """Lớp định nghĩa cấu trúc của một sản phẩm hải sản đơn lẻ"""
    def __init__(self, ma_hang, ten, phan_loai, so_luong, hinh_anh=""):
        self.ma_hang = ma_hang        # Mã hàng duy nhất (ví dụ: HS123)
        self.ten = ten                # Tên loại hải sản (ví dụ: Tôm Sú)
        self.phan_loai = phan_loai    # Phân loại nhóm mặt hàng (Tôm, Cá, Mực...)
        self.so_luong = int(so_luong) # Số lượng tồn kho lưu trữ dạng số nguyên (Kg)
        self.hinh_anh = hinh_anh      # Đường dẫn hình ảnh sản phẩm

    def to_dict(self):
        """Chuyển đổi các thông tin đối tượng thành dạng Dictionary để chuẩn bị ghi vào file JSON"""
        return {
            "ma_hang": self.ma_hang,
            "ten": self.ten,
            "phan_loai": self.phan_loai,
            "so_luong": self.so_luong,
            "hinh_anh": self.hinh_anh
        }


class HaiSanDatabase:
    """Lớp quản lý toàn bộ danh sách sản phẩm và xử lý các tác vụ cơ sở dữ liệu"""
    def __init__(self, file_path=None):
        self.sp_list = []          # Danh sách cục bộ chứa các đối tượng HaiSanItem sau khi đọc file
        self.load_data()           # Tự động nạp dữ liệu ngay khi khởi tạo đối tượng dữ liệu

    def load_data(self):
        """Đọc dữ liệu từ file JSON lên bộ nhớ và chuyển thành danh sách đối tượng"""
        self.sp_list = [] # Xóa sạch bộ nhớ tạm trước khi nạp lại dữ liệu mới nhất
        try:
            data = data_io.load_json_data(DATA_PATH)

            for item in data:
                # Chuyển đổi từng dict thành một đối tượng HaiSanItem chuyên nghiệp
                sp = HaiSanItem(
                    ma_hang=item.get("ma_hang"),
                    ten=item.get("ten"),
                    phan_loai=item.get("phan_loai"),
                    so_luong=item.get("so_luong", 0),
                    hinh_anh=item.get("hinh_anh", "")
                )
                self.sp_list.append(sp) # Thêm đối tượng vào danh sách quản lý chung
        except Exception as e:
            print(f"Lỗi đọc dữ liệu từ file JSON: {e}")

    def save_data(self):
        """Lưu toàn bộ danh sách đối tượng hiện tại xuống file dữ liệu JSON"""
        try:
            json_data = [sp.to_dict() for sp in self.sp_list]
            data_io.write_json_data(json_data, DATA_PATH)
        except Exception as e:
            print(f"Lỗi ghi dữ liệu xuống file JSON: {e}")

    def add_item(self, ten, phan_loai, so_luong, hinh_anh=""):
        """Tạo mã hàng ngẫu nhiên không trùng lập và thêm sản phẩm mới vào danh sách, hoặc cộng dồn số lượng nếu đã tồn tại"""
        # Kiểm tra nếu tên hàng đã tồn tại (không phân biệt hoa thường)
        for sp in self.sp_list:
            if sp.ten.strip().lower() == ten.strip().lower():
                sp.so_luong += int(so_luong)
                # Cập nhật thông tin phân loại hoặc hình ảnh nếu có mới
                if hinh_anh:
                    sp.hinh_anh = hinh_anh
                sp.phan_loai = phan_loai
                self.save_data()
                return sp, False # False nghĩa là không phải tạo mới

        ma_hang = f"HS{random.randint(1000, 99999)}" # Tạo mã ngẫu nhiên từ HS1000 đến HS99999
        # Kiểm tra vòng lặp: nếu mã đã tồn tại thì tạo lại mã khác để tránh trùng lặp
        while any(sp.ma_hang == ma_hang for sp in self.sp_list):
            ma_hang = f"HS{random.randint(1000, 99999)}"
        
        # Khởi tạo đối tượng mới và cập nhật vào hệ thống lưu trữ
        new_sp = HaiSanItem(ma_hang, ten, phan_loai, so_luong, hinh_anh)
        self.sp_list.append(new_sp)
        self.save_data() # Ghi cập nhật lại file
        return new_sp, True # True nghĩa là tạo mới

    def edit_item(self, ma_hang, ten_moi, phan_loai_moi, so_luong_moi, hinh_anh_moi=None):
        """Tìm sản phẩm theo mã hàng được chọn và cập nhật thông tin chỉnh sửa"""
        for sp in self.sp_list:
            if sp.ma_hang == ma_hang:
                sp.ten = ten_moi
                sp.phan_loai = phan_loai_moi
                sp.so_luong = int(so_luong_moi)
                if hinh_anh_moi is not None:
                    sp.hinh_anh = hinh_anh_moi
                self.save_data() # Đồng bộ lại dữ liệu xuống file JSON
                return True
        return False # Trả về False nếu không tìm thấy mã hàng phù hợp

    def delete_item(self, ma_hang):
        """Xóa sản phẩm ra khỏi danh sách dựa vào mã hàng cụ thể"""
        for sp in self.sp_list:
            if sp.ma_hang == ma_hang:
                self.sp_list.remove(sp) # Xóa đối tượng khỏi danh sách bộ nhớ
                self.save_data()        # Cập nhật lại file JSON sau khi xóa
                return True
        return False

    def update_quantity(self, ma_hang, so_luong_moi):
        """Cập nhật riêng số lượng hàng phục vụ cho tính năng Xuất Kho nhanh"""
        for sp in self.sp_list:
            if sp.ma_hang == ma_hang:
                sp.so_luong = int(so_luong_moi)
                self.save_data() # Ghi đè file dữ liệu mới
                return True
        return False