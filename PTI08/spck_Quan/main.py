import sys
import os
import json
from PyQt6.QtWidgets import QApplication, QMainWindow, QListWidgetItem, QMessageBox
from PyQt6.QtGui import QPixmap
from PyQt6 import uic

from models.models import QuanLyVoSinh
from widgets.dialog import HopThoaiThem, HopThoaiSua

FILE_TAI_KHOAN = "accounts.json"

def tai_tai_khoan():
    if not os.path.exists(FILE_TAI_KHOAN):
        return {}
    with open(FILE_TAI_KHOAN, "r", encoding="utf-8") as f:
        return json.load(f)

def luu_tai_khoan(tai_khoan):
    with open(FILE_TAI_KHOAN, "w", encoding="utf-8") as f:
        json.dump(tai_khoan, f, indent=4)


# === LỚP CỬA SỔ ĐĂNG NHẬP ===
class CuaSoDangNhap(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi(os.path.join("ui", "login.ui"), self)
        
        self.loginBtn.clicked.connect(self.xu_ly_dang_nhap)
        self.registerBtn.clicked.connect(self.mo_dang_ky)

    def xu_ly_dang_nhap(self):
        ten_dang_nhap = self.usernameInput.text().strip()
        mat_khau = self.passwordInput.text().strip()
        
        danh_sach_tai_khoan = tai_tai_khoan()
        if ten_dang_nhap in danh_sach_tai_khoan and danh_sach_tai_khoan[ten_dang_nhap] == mat_khau:
            self.cua_so_chinh = CuaSoChinh()
            self.cua_so_chinh.show()
            self.close()
        else:
            QMessageBox.warning(self, "Lỗi đăng nhập", "Sai tên đăng nhập hoặc mật khẩu!")

    def mo_dang_ky(self):
        self.cua_so_dang_ky = CuaSoDangKy()
        self.cua_so_dang_ky.show()
        self.close()


# === LỚP CỬA SỔ ĐĂNG KÝ ===
class CuaSoDangKy(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi(os.path.join("ui", "register.ui"), self)
        
        self.registerBtn.clicked.connect(self.xu_ly_dang_ky)
        self.loginBtn.clicked.connect(self.mo_dang_nhap)

    def xu_ly_dang_ky(self):
        ten_dang_nhap = self.usernameInput.text().strip()
        mat_khau = self.passwordInput.text().strip()
        xac_nhan_mat_khau = self.confirmPasswordInput.text().strip()
        
        if not ten_dang_nhap or not mat_khau:
            QMessageBox.warning(self, "Lỗi", "Vui lòng nhập đủ thông tin!")
            return
            
        if mat_khau != xac_nhan_mat_khau:
            QMessageBox.warning(self, "Lỗi", "Mật khẩu xác nhận không khớp!")
            return
            
        danh_sach_tai_khoan = tai_tai_khoan()
        if ten_dang_nhap in danh_sach_tai_khoan:
            QMessageBox.warning(self, "Lỗi", "Tên đăng nhập đã tồn tại!")
            return
            
        danh_sach_tai_khoan[ten_dang_nhap] = mat_khau
        luu_tai_khoan(danh_sach_tai_khoan)
        
        QMessageBox.information(self, "Thành công", "Đăng ký thành công! Vui lòng đăng nhập.")
        self.mo_dang_nhap()

    def mo_dang_nhap(self):
        self.cua_so_dang_nhap = CuaSoDangNhap()
        self.cua_so_dang_nhap.show()
        self.close()


# === LỚP CỬA SỔ CHÍNH ===
class CuaSoChinh(QMainWindow):
    DUONG_DAN_UI = os.path.join("ui", "main_window1.ui")

    def __init__(self, parent=None):
        super().__init__(parent)
        uic.loadUi(self.DUONG_DAN_UI, self)
        
        self.db = QuanLyVoSinh()
        
        self.cai_dat_trang_quan_ly()
        
        self.homeButton.clicked.connect(self.khi_bam_nut_trang_chu)
        self.CRUDButton.clicked.connect(self.khi_bam_nut_quan_ly)
        self.exitButton.clicked.connect(self.dang_xuat)
        
        self.stackedWidget.setCurrentWidget(self.homePage)

    # === HÀM CÀI ĐẶT TRANG QUẢN LÝ (CRUD) ===
    def cai_dat_trang_quan_ly(self):
        self.lam_moi_danh_sach()
        
        self.addButton.clicked.connect(self.them_vo_sinh)
        self.editButton.clicked.connect(self.sua_vo_sinh)
        self.removeButton.clicked.connect(self.xoa_vo_sinh)
        
        self.memberList.itemSelectionChanged.connect(self.hien_thi_chi_tiet)
        
    # === HÀM LÀM MỚI DANH SÁCH ===
    def lam_moi_danh_sach(self):
        self.memberList.clear()
        danh_sach_ten = self.db.lay_danh_sach_ten()
        for ten in danh_sach_ten:
            vo_sinh = self.db.tim_vo_sinh_theo_ten(ten)
            van_ban_hien_thi = f"{vo_sinh.ten} - {vo_sinh.cap_dai} - {vo_sinh.ngay_nhap_hoc}"
            muc_danh_sach = QListWidgetItem(van_ban_hien_thi)
            muc_danh_sach.setData(100, vo_sinh.ten)
            self.memberList.addItem(muc_danh_sach)

    # === HÀM HIỂN THỊ CHI TIẾT (HÌNH ẢNH & THÔNG TIN) ===
    def hien_thi_chi_tiet(self):
        cac_muc_da_chon = self.memberList.selectedItems()
        if not cac_muc_da_chon:
            self.infoLabel.setText("Vui lòng chọn võ sinh")
            self.imageLabel.clear()
            self.imageLabel.setText("Chưa có ảnh")
            return
            
        ten_da_chon = cac_muc_da_chon[0].data(100)
        vo_sinh = self.db.tim_vo_sinh_theo_ten(ten_da_chon)
        if vo_sinh:
            self.infoLabel.setText(f"{vo_sinh.ten}\n{vo_sinh.cap_dai}")
            
            if vo_sinh.anh and os.path.exists(vo_sinh.anh):
                pixmap = QPixmap(vo_sinh.anh)
                self.imageLabel.setPixmap(pixmap)
            else:
                self.imageLabel.clear()
                self.imageLabel.setText("Không có ảnh")

    def khi_bam_nut_trang_chu(self):
        self.stackedWidget.setCurrentWidget(self.homePage)
        
    def khi_bam_nut_quan_ly(self):
        self.stackedWidget.setCurrentWidget(self.CRUDPage)

    def dang_xuat(self):
        self.cua_so_dang_nhap = CuaSoDangNhap()
        self.cua_so_dang_nhap.show()
        self.close()

    # === HÀM THÊM VÕ SINH ===
    def them_vo_sinh(self):
        hop_thoai = HopThoaiThem()
        if hop_thoai.exec():
            du_lieu_moi = hop_thoai.lay_du_lieu_nhap()
            if du_lieu_moi.get("ten"):
                self.db.them_vo_sinh(du_lieu_moi)
                self.lam_moi_danh_sach()
            else:
                QMessageBox.warning(self, "Lỗi", "Họ và tên không được để trống!")

    # === HÀM SỬA VÕ SINH ===
    def sua_vo_sinh(self):
        cac_muc_da_chon = self.memberList.selectedItems()
        if not cac_muc_da_chon:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng chọn một võ sinh để sửa.")
            return
            
        ten_da_chon = cac_muc_da_chon[0].data(100)
        vo_sinh = self.db.tim_vo_sinh_theo_ten(ten_da_chon)
        
        if vo_sinh:
            hop_thoai = HopThoaiSua(vo_sinh)
            if hop_thoai.exec():
                du_lieu_moi = hop_thoai.lay_du_lieu_nhap()
                if du_lieu_moi.get("ten"):
                    self.db.sua_vo_sinh(ten_da_chon, du_lieu_moi)
                    self.lam_moi_danh_sach()
                else:
                    QMessageBox.warning(self, "Lỗi", "Họ và tên không được để trống!")

    # === HÀM XÓA VÕ SINH ===
    def xoa_vo_sinh(self):
        cac_muc_da_chon = self.memberList.selectedItems()
        if not cac_muc_da_chon:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng chọn một võ sinh để xóa.")
            return
            
        ten_da_chon = cac_muc_da_chon[0].data(100)
        
        xac_nhan = QMessageBox.question(
            self, "Xác nhận xóa", f"Bạn có chắc chắn muốn xóa võ sinh '{ten_da_chon}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if xac_nhan == QMessageBox.StandardButton.Yes:
            self.db.xoa_vo_sinh(ten_da_chon)
            self.lam_moi_danh_sach()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    cua_so = CuaSoDangNhap()
    cua_so.show()
    sys.exit(app.exec())
