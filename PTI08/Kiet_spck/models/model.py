import os
import json

class StoryItem:
    def __init__(self, ma_truyen, ten_truyen, tac_gia, tom_tat, anh_bia, chapters=None):
        self.ma_truyen = ma_truyen
        self.ten_truyen = ten_truyen
        self.tac_gia = tac_gia
        self.tom_tat = tom_tat
        self.anh_bia = anh_bia
        if chapters is None:
            self.chapters = {}
        else:
            self.chapters = chapters

    def to_dict(self):
        return {
            "ma_truyen": self.ma_truyen,
            "ten_truyen": self.ten_truyen,
            "tac_gia": self.tac_gia,
            "tom_tat": self.tom_tat,
            "anh_bia": self.anh_bia,
            "chapters": self.chapters
        }

class StoryDatabase:
    def __init__(self):
        self.sp_list = []
        self.filepath = os.path.join("data", "truyen.json")
        self.load_data()

    # ĐỌC DỮ LIỆU TỪ FILE JSON VÀO DANH SÁCH ĐỐI TƯỢNG
    def load_data(self):
        raw_data = []
        if os.path.exists(self.filepath):
            with open(self.filepath, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content:
                    raw_data = json.loads(content)
                    
        self.sp_list = []
        for item in raw_data:
            story = StoryItem(
                item.get("ma_truyen", ""),
                item.get("ten_truyen", ""),
                item.get("tac_gia", ""),
                item.get("tom_tat", ""),
                item.get("anh_bia", ""),
                item.get("chapters", {})
            )
            self.sp_list.append(story)

    # GHI DANH SÁCH ĐỐI TƯỢNG VÀO FILE JSON
    def save_data(self):
        data = []
        for sp in self.sp_list:
            data.append(sp.to_dict())
            
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    # THÊM ĐỐI TƯỢNG TRUYỆN MỚI
    def add_item(self, ten_truyen, tac_gia, tom_tat, anh_bia):
        new_id = f"T{len(self.sp_list) + 1:04d}"
        new_story = StoryItem(new_id, ten_truyen, tac_gia, tom_tat, anh_bia)
        self.sp_list.append(new_story)
        self.save_data()

    # CẬP NHẬT THÔNG TIN ĐỐI TƯỢNG TRUYỆN
    def edit_item(self, ma_truyen, ten_truyen, tac_gia, tom_tat, anh_bia):
        for sp in self.sp_list:
            if sp.ma_truyen == ma_truyen:
                sp.ten_truyen = ten_truyen
                sp.tac_gia = tac_gia
                sp.tom_tat = tom_tat
                sp.anh_bia = anh_bia
                self.save_data()
                return True
        return False

    # XÓA ĐỐI TƯỢNG TRUYỆN
    def delete_item(self, ma_truyen):
        for i, sp in enumerate(self.sp_list):
            if sp.ma_truyen == ma_truyen:
                del self.sp_list[i]
                self.save_data()
                return True
        return False
