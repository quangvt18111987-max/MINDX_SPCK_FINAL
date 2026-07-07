import os
from functools import partial
from PyQt6.QtWidgets import (QWidget, QTableWidgetItem, QPushButton, QMessageBox, 
                             QInputDialog, QFileDialog, QHeaderView)
from PyQt6.QtGui import QIcon, QPixmap
from PyQt6.QtCore import QSize, Qt
from PyQt6 import uic
from models.model import HaiSanDatabase

# Đường dẫn tuyệt đối tới thư mục gốc dự án
CURRENT_DIR = os.path.dirname(os.path.realpath(__file__))
PROJECT_DIR = os.path.dirname(CURRENT_DIR)


class QuanLyWidget(QWidget):
    """Giao diện quản lý, thực hiện thao tác Thêm, Sửa, Xóa và Xuất kho trên bảng sản phẩm"""
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window # Giữ liên kết với MainWindow để gọi hàm ghi lịch sử
        self.db = HaiSanDatabase()
        self.current_image_path = "" # Lưu tạm đường dẫn hình ảnh được chọn
        
        # Đường dẫn tuyệt đối tới file UI
        ui_path = os.path.join(PROJECT_DIR, "ui", "quan_ly_sp.ui")
        uic.loadUi(ui_path, self)
        
        # Thiết lập bảng để hiển thị hình ảnh
        self.tableProducts.verticalHeader().setDefaultSectionSize(80) # Chiều cao dòng 80px
        self.tableProducts.setIconSize(QSize(80, 80)) # Kích thước icon
        
        # Responsive Table: Giúp bảng kéo giãn lấp đầy vùng trống
        header = self.tableProducts.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.tableProducts.setColumnWidth(0, 100) # Cột hình ảnh 100px
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents) # Mã hàng
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)          # Tên hải sản chiếm không gian còn lại
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents) # Phân loại
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents) # Tồn kho
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        self.tableProducts.setColumnWidth(5, 120) # Cột thao tác xuất kho
        
        if hasattr(self, 'btnBackHome'):
            self.btnBackHome.clicked.connect(self.main_window.chuyen_sang_trang_chu)
            
        self.btnChooseImage.clicked.connect(self.chon_hinh_anh)
        self.btnAddProduct.clicked.connect(self.them_hai_san)
        self.btnEditProduct.clicked.connect(self.sua_hai_san)
        self.btnDeleteProduct.clicked.connect(self.xoa_hai_san)
        
        self.tableProducts.itemClicked.connect(self.nap_du_lieu_dong_duoc_chon)
        self.load_table_data()

    def get_product_name_input(self):
        if hasattr(self, 'inpProductName'): return self.inpProductName.text().strip()
        elif hasattr(self, 'txtTen'): return self.txtTen.text().strip()
        return ""

    def set_product_name_input(self, text):
        if hasattr(self, 'inpProductName'): self.inpProductName.setText(text)
        elif hasattr(self, 'txtTen'): self.txtTen.setText(text)

    def resolve_image_path(self, hinh_anh):
        """Chuyển đổi đường dẫn hình ảnh tương đối thành tuyệt đối dựa trên thư mục gốc dự án"""
        if not hinh_anh:
            return ""
        # Nếu đã là đường dẫn tuyệt đối và tồn tại, dùng luôn
        if os.path.isabs(hinh_anh) and os.path.exists(hinh_anh):
            return hinh_anh
        # Thử ghép với thư mục gốc dự án
        abs_path = os.path.join(PROJECT_DIR, hinh_anh)
        if os.path.exists(abs_path):
            return abs_path
        return hinh_anh  # Trả về nguyên bản nếu không tìm thấy

    def chon_hinh_anh(self):
        """Mở cửa sổ chọn file ảnh và hiển thị preview"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Chọn Hình Ảnh", "", "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        if file_path:
            # Tạo đường dẫn tương đối (rất tốt khi copy app sang máy khác)
            if file_path.startswith(PROJECT_DIR):
                self.current_image_path = os.path.relpath(file_path, PROJECT_DIR).replace('\\', '/')
            else:
                # Nếu ảnh nằm ngoài, dùng đường dẫn tuyệt đối tạm (thực tế nên copy vào project)
                self.current_image_path = file_path
                
            # Hiển thị preview
            pixmap = QPixmap(file_path)
            if not pixmap.isNull():
                self.lblImagePreview.setPixmap(pixmap.scaled(80, 80, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
                self.lblImagePreview.setText("")

    def load_table_data(self):
        self.tableProducts.setRowCount(0)
        self.db.load_data()
        for sp in self.db.sp_list:
            self.add_row_to_table(sp.ma_hang, sp.ten, sp.phan_loai, sp.so_luong, sp.hinh_anh)

    def them_hai_san(self):
        """Thu nhập dữ liệu từ biểu mẫu và gọi lớp Model thực hiện thêm sản phẩm mới hoặc cộng dồn số lượng"""
        ten_sp = self.get_product_name_input()
        phan_loai = self.comboCategory.currentText()
        so_luong = self.spinQuantity.value()

        if not ten_sp:
            QMessageBox.warning(self, "Lỗi nhập liệu", "Vui lòng nhập tên loại hải sản!")
            return

        result = self.db.add_item(ten_sp, phan_loai, so_luong, self.current_image_path)
        # Kiểm tra xem add_item trả về tuple hay object (cho tính tương thích ngược nếu cần)
        if isinstance(result, tuple):
            new_sp, is_new = result
        else:
            new_sp = result
            is_new = True
        
        self.load_table_data()
        self.lam_sach_o_nhap()
        
        if is_new:
            self.main_window.add_history_log(f"Nhập kho mặt hàng mới: {ten_sp} ({so_luong} Kg) - Mã: {new_sp.ma_hang}")
            QMessageBox.information(self, "Thành công", f"Đã thêm mới hải sản thành công: {ten_sp}")
        else:
            self.main_window.add_history_log(f"Cộng dồn kho mặt hàng đã có: {ten_sp} (+{so_luong} Kg) - Mã: {new_sp.ma_hang}")
            QMessageBox.information(self, "Thành công", f"Đã cộng dồn {so_luong} Kg vào mặt hàng: {ten_sp}")

    def add_row_to_table(self, ma_hang, ten_sp, phan_loai, so_luong, hinh_anh):
        row = self.tableProducts.rowCount()
        self.tableProducts.insertRow(row)
        
        # Cột Hình Ảnh — dùng đường dẫn tuyệt đối để luôn hiển thị đúng
        item_img = QTableWidgetItem()
        abs_img_path = self.resolve_image_path(hinh_anh)
        if abs_img_path and os.path.exists(abs_img_path):
            item_img.setIcon(QIcon(abs_img_path))
        else:
            item_img.setText("Không ảnh")
        item_img.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        self.tableProducts.setItem(row, 0, item_img)
        
        self.tableProducts.setItem(row, 1, QTableWidgetItem(ma_hang))
        self.tableProducts.setItem(row, 2, QTableWidgetItem(ten_sp))
        self.tableProducts.setItem(row, 3, QTableWidgetItem(phan_loai))
        
        item_qty = QTableWidgetItem(str(so_luong))
        item_qty.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        self.tableProducts.setItem(row, 4, item_qty)

        # Truyền ma_hang thay vì row index để tránh bug khi bảng thay đổi
        btn_xuat = QPushButton("📦 Xuất Kho")
        btn_xuat.setStyleSheet("background-color: #ff9e64; color: black; font-weight: bold; border-radius: 4px;")
        btn_xuat.clicked.connect(partial(self.handle_xuat_kho, ma_hang))
        self.tableProducts.setCellWidget(row, 5, btn_xuat) # Thao tác ở cột 5

    def handle_xuat_kho(self, ma_hang):
        """Xử lý sự kiện xuất kho hàng, trừ số lượng tồn — tìm theo mã hàng thay vì row index"""
        # Tìm dòng tương ứng với mã hàng trên bảng hiện tại
        row = -1
        for r in range(self.tableProducts.rowCount()):
            if self.tableProducts.item(r, 1) and self.tableProducts.item(r, 1).text() == ma_hang:
                row = r
                break

        if row < 0:
            return

        ten_sp = self.tableProducts.item(row, 2).text()
        ton_kho = int(self.tableProducts.item(row, 4).text())

        if ton_kho <= 0:
            QMessageBox.warning(self, "Hết hàng", f"Sản phẩm {ten_sp} đã hết hàng trong kho!")
            return

        so_luong_xuat, ok = QInputDialog.getInt(self, "Xuất Kho", f"Nhập số lượng Kg cần xuất cho {ten_sp}:", 1, 1, ton_kho)
        if ok:
            ton_moi = ton_kho - so_luong_xuat
            self.db.update_quantity(ma_hang, ton_moi)
            self.load_table_data()
            
            self.main_window.add_history_log(f"Xuất kho thành công {so_luong_xuat} Kg {ten_sp} (Mã: {ma_hang}). Tồn kho còn lại: {ton_moi} Kg")
            QMessageBox.information(self, "Thành công", f"Đã xuất kho thành công {so_luong_xuat} Kg {ten_sp}!")

    def sua_hai_san(self):
        """Thu thập dữ liệu mới và thực hiện cập nhật chỉnh sửa"""
        row = self.tableProducts.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Thông báo", "Vui lòng chọn một dòng sản phẩm trên bảng để thực hiện Sửa!")
            return

        ma_hang = self.tableProducts.item(row, 1).text()
        ten_moi = self.get_product_name_input()
        phan_loai_moi = self.comboCategory.currentText()
        so_luong_moi = self.spinQuantity.value()

        if not ten_moi:
            QMessageBox.warning(self, "Lỗi", "Tên hải sản sửa đổi không được phép để trống!")
            return

        self.db.edit_item(ma_hang, ten_moi, phan_loai_moi, so_luong_moi, self.current_image_path)
        
        self.load_table_data()
        self.lam_sach_o_nhap()
        
        self.main_window.add_history_log(f"Cập nhật thông tin mã hàng {ma_hang}: Tên mới: {ten_moi}, SL mới: {so_luong_moi} Kg")
        QMessageBox.information(self, "Thành công", f"Đã cập nhật thông tin mã hàng {ma_hang}!")

    def xoa_hai_san(self):
        """Xóa sản phẩm được chọn sau khi người dùng xác nhận"""
        row = self.tableProducts.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Thông báo", "Vui lòng click chọn dòng sản phẩm muốn xóa trên bảng hiển thị!")
            return

        ma_hang = self.tableProducts.item(row, 1).text()
        ten_sp = self.tableProducts.item(row, 2).text()

        xac_nhan = QMessageBox.question(self, "Xác nhận xóa", f"Bạn có chắc chắn muốn xóa sản phẩm {ten_sp} khỏi kho hàng không?",
                                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if xac_nhan == QMessageBox.StandardButton.Yes:
            self.db.delete_item(ma_hang)
            self.load_table_data()
            self.lam_sach_o_nhap()
            
            self.main_window.add_history_log(f"Xóa vĩnh viễn sản phẩm {ten_sp} (Mã hàng: {ma_hang}) ra khỏi hệ thống")
            QMessageBox.information(self, "Thành công", f"Đã xóa sản phẩm {ten_sp} ra khỏi hệ thống cơ sở dữ liệu.")

    def nap_du_lieu_dong_duoc_chon(self, item):
        row = item.row()
        ma_hang = self.tableProducts.item(row, 1).text()
        self.set_product_name_input(self.tableProducts.item(row, 2).text())
        self.comboCategory.setCurrentText(self.tableProducts.item(row, 3).text())
        self.spinQuantity.setValue(int(self.tableProducts.item(row, 4).text()))
        
        # Tìm lại hình ảnh từ DB vì trên bảng chỉ lưu icon
        for sp in self.db.sp_list:
            if sp.ma_hang == ma_hang:
                self.current_image_path = sp.hinh_anh
                abs_img_path = self.resolve_image_path(sp.hinh_anh)
                if abs_img_path and os.path.exists(abs_img_path):
                    pixmap = QPixmap(abs_img_path)
                    self.lblImagePreview.setPixmap(pixmap.scaled(80, 80, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
                    self.lblImagePreview.setText("")
                else:
                    self.lblImagePreview.clear()
                    self.lblImagePreview.setText("Ảnh")
                break

    def lam_sach_o_nhap(self):
        if hasattr(self, 'inpProductName'): self.inpProductName.clear()
        if hasattr(self, 'txtTen'): self.txtTen.clear()
        self.spinQuantity.setValue(0)
        self.current_image_path = ""
        self.lblImagePreview.clear()
        self.lblImagePreview.setText("Ảnh")
