from data import data_io
import operator

# === ĐỐI TƯỢNG VÕ SINH ===
class VoSinh:
    def __init__(self, ma_so, ten, ngay_nhap_hoc, anh=None, cap_dai=None, so_dien_thoai=None):
        self.ma_so = ma_so
        self.ten = ten
        self.ngay_nhap_hoc = ngay_nhap_hoc
        self.anh = anh
        self.cap_dai = cap_dai
        self.so_dien_thoai = so_dien_thoai

    def cap_nhat(self, du_lieu_moi: dict):
        """Cập nhật thuộc tính từ dict, chỉ cập nhật khi giá trị mới có nội dung"""
        for thuoc_tinh, gia_tri in du_lieu_moi.items():
            if gia_tri:
                setattr(self, thuoc_tinh, gia_tri)


# === LỚP QUẢN LÝ VÕ SINH (DATABASE) ===
class QuanLyVoSinh:
    def __init__(self):
        self.danh_sach_vo_sinh = list()
        self.du_lieu_tu_dien = data_io.doc_du_lieu_json()
        self.tai_du_lieu()

    def tai_du_lieu(self):
        self.danh_sach_vo_sinh.clear()
        for du_lieu in self.du_lieu_tu_dien:
            vo_sinh = VoSinh(
                ma_so=du_lieu.get("ma_so"),
                ten=du_lieu.get("ten"),
                ngay_nhap_hoc=du_lieu.get("ngay_nhap_hoc"),
                anh=du_lieu.get("anh"),
                cap_dai=du_lieu.get("cap_dai"),
                so_dien_thoai=du_lieu.get("so_dien_thoai")
            )
            self.danh_sach_vo_sinh.append(vo_sinh)

    def chuyen_doi_sang_tu_dien(self):
        self.du_lieu_tu_dien = []
        for muc in self.danh_sach_vo_sinh:
            self.du_lieu_tu_dien.append({
                "ma_so": muc.ma_so,
                "ten": muc.ten,
                "ngay_nhap_hoc": muc.ngay_nhap_hoc,
                "anh": muc.anh,
                "cap_dai": muc.cap_dai,
                "so_dien_thoai": muc.so_dien_thoai
            })

    def luu_vao_file(self):
        self.chuyen_doi_sang_tu_dien()
        data_io.ghi_du_lieu_json(self.du_lieu_tu_dien)

    def them_vo_sinh(self, tu_dien_vo_sinh):
        ma_moi = 1
        if self.danh_sach_vo_sinh:
            ma_moi = max(muc.ma_so for muc in self.danh_sach_vo_sinh) + 1
        
        tu_dien_vo_sinh["ma_so"] = ma_moi
        
        vo_sinh_moi = VoSinh(
            ma_so=ma_moi,
            ten=tu_dien_vo_sinh.get("ten"),
            ngay_nhap_hoc=tu_dien_vo_sinh.get("ngay_nhap_hoc"),
            anh=tu_dien_vo_sinh.get("anh"),
            cap_dai=tu_dien_vo_sinh.get("cap_dai"),
            so_dien_thoai=tu_dien_vo_sinh.get("so_dien_thoai")
        )
        self.danh_sach_vo_sinh.append(vo_sinh_moi)
        self.luu_vao_file()

    def sua_vo_sinh(self, ten, tu_dien_moi):
        muc = self.tim_vo_sinh_theo_ten(ten)
        if muc:
            muc.cap_nhat(tu_dien_moi)
            self.luu_vao_file()

    def xoa_vo_sinh(self, ten):
        muc = self.tim_vo_sinh_theo_ten(ten)
        if muc:
            self.danh_sach_vo_sinh.remove(muc)
            self.luu_vao_file()

    def tim_vo_sinh_theo_ten(self, ten) -> VoSinh:
        for muc in self.danh_sach_vo_sinh:
            if muc.ten == ten:
                return muc
        return None

    def lay_danh_sach_ten(self) -> list[str]:
        return [muc.ten for muc in self.danh_sach_vo_sinh]
