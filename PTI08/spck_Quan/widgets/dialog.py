import os
from PyQt6.QtWidgets import QDialog, QFileDialog
from PyQt6 import uic
from PyQt6.QtCore import QDate, QDir

THU_MUC_UI = "ui"

# === LỚP HỘP THOẠI THÊM VÕ SINH ===
class HopThoaiThem(QDialog):
    DUONG_DAN_UI = os.path.join(THU_MUC_UI, "add_dialog.ui")

    def __init__(self):
        super().__init__()
        uic.loadUi(self.DUONG_DAN_UI, self)
        
        self.uploadImgButton.clicked.connect(self.chon_anh)
        self.joinDateInput.setDate(QDate.currentDate())

    def chon_anh(self):
        ten_file, _ = QFileDialog.getOpenFileName(
            self, "Chọn ảnh đại diện", "", "Images (*.png *.jpg *.jpeg)"
        )
        if ten_file:
            duong_dan_tuong_doi = QDir.current().relativeFilePath(ten_file)
            self.imageInput.setText(duong_dan_tuong_doi)

    def lay_du_lieu_nhap(self) -> dict:
        return {
            "ten": self.nameInput.text().strip(),
            "ngay_nhap_hoc": self.joinDateInput.date().toString("MMM yyyy"),
            "cap_dai": self.beltInput.currentText(),
            "so_dien_thoai": self.phoneInput.text().strip(),
            "anh": self.imageInput.text().strip()
        }


# === LỚP HỘP THOẠI SỬA VÕ SINH ===
class HopThoaiSua(QDialog):
    DUONG_DAN_UI = os.path.join(THU_MUC_UI, "edit_dialog.ui")

    def __init__(self, vo_sinh):
        super().__init__()
        uic.loadUi(self.DUONG_DAN_UI, self)
        
        self.uploadImgButton.clicked.connect(self.chon_anh)
        
        self.nameInput.setText(vo_sinh.ten)
        
        ngay = QDate.fromString(vo_sinh.ngay_nhap_hoc, "MMM yyyy")
        if ngay.isValid():
            self.joinDateInput.setDate(ngay)
            
        self.beltInput.setCurrentText(vo_sinh.cap_dai)
        self.phoneInput.setText(vo_sinh.so_dien_thoai if vo_sinh.so_dien_thoai else "")
        self.imageInput.setText(vo_sinh.anh if vo_sinh.anh else "")

    def chon_anh(self):
        ten_file, _ = QFileDialog.getOpenFileName(
            self, "Chọn ảnh đại diện", "", "Images (*.png *.jpg *.jpeg)"
        )
        if ten_file:
            duong_dan_tuong_doi = QDir.current().relativeFilePath(ten_file)
            self.imageInput.setText(duong_dan_tuong_doi)

    def lay_du_lieu_nhap(self) -> dict:
        return {
            "ten": self.nameInput.text().strip(),
            "ngay_nhap_hoc": self.joinDateInput.date().toString("MMM yyyy"),
            "cap_dai": self.beltInput.currentText(),
            "so_dien_thoai": self.phoneInput.text().strip(),
            "anh": self.imageInput.text().strip()
        }
