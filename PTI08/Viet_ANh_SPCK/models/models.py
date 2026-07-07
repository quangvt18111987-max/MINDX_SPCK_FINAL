from data import data_io

# LỚP ĐẠI DIỆN CHO MỘT SẢN PHẨM GIÀY (MODEL).
class SneakerItem:
    def __init__(self, ma, ten, hang, size, nam, tinhtrang, soluong, gia, image_path=""):
        self.ma = ma
        self.ten = ten
        self.hang = hang
        self.size = size
        self.nam = nam
        self.tinhtrang = tinhtrang
        self.soluong = int(soluong)
        self.gia = int(gia)
        self.image_path = image_path

    # CẬP NHẬT CÁC THUỘC TÍNH CỦA SẢN PHẨM TỪ MỘT DICTIONARY MỚI.
    def update(self, new_data):
        for key, value in new_data.items():
            if key in self.__dict__ and value is not None:
                setattr(self, key, value)

    # CHUYỂN ĐỔI ĐỐI TƯỢNG GIÀY THÀNH DICTIONARY ĐỂ CHUẨN BỊ LƯU VÀO FILE JSON.
    def to_dict(self):
        return {
            "ma": self.ma,
            "ten": self.ten,
            "hang": self.hang,
            "size": self.size,
            "nam": self.nam,
            "tinhtrang": self.tinhtrang,
            "soluong": self.soluong,
            "gia": self.gia,
            "image_path": self.image_path
        }


# LỚP QUẢN LÝ KHO DỮ LIỆU GIÀY, CHỊU TRÁCH NHIỆM CRUD (THÊM/SỬA/XÓA).
class SneakerDatabase:
    def __init__(self):
        self.sneaker_item_list = []
        # ĐỌC DỮ LIỆU JSON THÔ TỪ TẦNG DATA
        self.sneaker_dict_data = data_io.load_json_data()
        self.load_data()

    # KHỞI TẠO MẢNG CÁC ĐỐI TƯỢNG GIÀY TỪ DỮ LIỆU JSON THÔ.
    def load_data(self):
        self.sneaker_item_list = []
        for d in self.sneaker_dict_data:
            item = SneakerItem(
                d.get("ma", ""), d.get("ten", ""), d.get("hang", ""),
                d.get("size", ""), d.get("nam", ""), d.get("tinhtrang", ""),
                d.get("soluong", 1), d.get("gia", 0), d.get("image_path", "")
            )
            self.sneaker_item_list.append(item)

    # ĐỒNG BỘ MẢNG ĐỐI TƯỢNG NGƯỢC LẠI THÀNH MẢNG DICTIONARY.
    def items_to_data(self):
        self.sneaker_dict_data = [item.to_dict() for item in self.sneaker_item_list]

    # GHI TOÀN BỘ DỮ LIỆU HIỆN TẠI VÀO FILE JSON.
    def save(self):
        self.items_to_data()
        data_io.write_json_data(self.sneaker_dict_data)

    # THÊM MỘT SẢN PHẨM GIÀY MỚI VÀO KHO.
    def add_item(self, sneaker_dict):
        ma = sneaker_dict.get("ma")
        # KHÔNG CHO PHÉP THÊM NẾU TRÙNG MÃ SKU
        if not ma or self.get_item_by_ma(ma):
            return False
        item = SneakerItem(**sneaker_dict)
        self.sneaker_item_list.append(item)
        self.save()
        return True

    # CẬP NHẬT THÔNG TIN CỦA MỘT ĐÔI GIÀY DỰA THEO MÃ SKU.
    def edit_item(self, ma, new_dict):
        item = self.get_item_by_ma(ma)
        if item:
            item.update(new_dict)
            self.save()
            return True
        return False

    # XÓA MỘT SẢN PHẨM GIÀY KHỎI KHO DỰA THEO MÃ SKU.
    def delete_item(self, ma):
        item = self.get_item_by_ma(ma)
        if item:
            self.sneaker_item_list.remove(item)
            self.save()
            return True
        return False

    # TÌM KIẾM MỘT ĐÔI GIÀY THEO MÃ SKU.
    def get_item_by_ma(self, ma):
        for item in self.sneaker_item_list:
            if item.ma == ma:
                return item
        return None
