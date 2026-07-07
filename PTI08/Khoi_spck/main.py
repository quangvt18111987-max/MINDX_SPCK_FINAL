import sys
import os
from datetime import datetime
from PyQt6.QtWidgets import (QMainWindow, QWidget, QTableWidgetItem, 
                             QPushButton, QMessageBox)
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
from PyQt6 import uic

from models.model import HaiSanDatabase
from widgets.dialog import QuanLyWidget
from data import data_io

CURRENT_DIR = os.path.dirname(os.path.realpath(__file__))
HISTORY_PATH = os.path.join(CURRENT_DIR, "data", "history.json")


class MainWindow(QMainWindow):
    """Màn hình chính chứa thanh Menu điều hướng bên trái và các trang nội dung chính"""
    def __init__(self, auth_manager):
        super().__init__()
        self.auth_manager = auth_manager # Quản lý luồng đăng nhập
        
        # Nạp giao diện của trang chủ từ file UI thiết kế
        uic.loadUi(os.path.join(CURRENT_DIR, "ui", "trang_chu.ui"), self)
        
        # Load ảnh banner AI vào trang chủ
        banner_path = os.path.join(CURRENT_DIR, "ui", "images", "bg_trangchu.png")
        if os.path.exists(banner_path) and hasattr(self, 'lblBanner'):
            pixmap = QPixmap(banner_path)
            self.lblBanner.setPixmap(pixmap.scaled(
                800, 550, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation
            ))
        
        # Nhúng trang quản lý sản phẩm vào khu vực Placeholder trống ở trang chủ
        self.quanly_widget = QuanLyWidget(self)
        if hasattr(self, 'verticalLayout_ProductsPlaceholder') and hasattr(self, 'lblPlaceholder'):
            self.verticalLayout_ProductsPlaceholder.removeWidget(self.lblPlaceholder)
            self.lblPlaceholder.deleteLater() 
            self.verticalLayout_ProductsPlaceholder.addWidget(self.quanly_widget)
        
        # Kết nối sự kiện nhấp chuột cho các nút bấm chuyển trang ở Menu Sidebar trái
        self.btnNavHome.clicked.connect(self.chuyen_sang_trang_chu)
        self.btnNavProducts.clicked.connect(self.chuyen_sang_trang_quan_ly)
        self.btnNavInventory.clicked.connect(self.chuyen_sang_trang_lich_su)
        self.btnNavLogout.clicked.connect(self.auth_manager.show_login)

        # Tải lại toàn bộ lịch sử cũ đã lưu từ trước lên widget trang chủ
        self.load_history_data()

    def update_sidebar_buttons(self, clicked_btn):
        """Hàm bật trạng thái sáng đèn (Checked) cho nút menu đang được chọn"""
        self.btnNavHome.setChecked(clicked_btn == self.btnNavHome)
        self.btnNavProducts.setChecked(clicked_btn == self.btnNavProducts)
        self.btnNavInventory.setChecked(clicked_btn == self.btnNavInventory)

    def chuyen_sang_trang_chu(self):
        """Chuyển đổi giao diện hiển thị sang màn hình Tổng quan hệ thống"""
        self.stackedWidget.setCurrentWidget(self.pageHome)
        self.update_sidebar_buttons(self.btnNavHome)
        self.load_history_data() # Làm mới lại lịch sử mỗi khi quay về trang chủ

    def chuyen_sang_trang_quan_ly(self):
        """Chuyển đổi giao diện sang màn hình Bảng quản lý kho sản phẩm hải sản"""
        self.stackedWidget.setCurrentWidget(self.pageProducts)
        self.update_sidebar_buttons(self.btnNavProducts)
        self.quanly_widget.load_table_data()

    def chuyen_sang_trang_lich_su(self):
        """Chuyển đổi giao diện sang màn hình Lịch sử hoạt động"""
        self.stackedWidget.setCurrentWidget(self.pageInventory)
        self.update_sidebar_buttons(self.btnNavInventory)

    # =====================================================================
    # HỆ THỐNG XỬ LÝ LỊCH SỬ HOẠT ĐỘNG
    # =====================================================================
    def load_history_data(self):
        """Đọc lịch sử từ file JSON và đưa vào QListWidget trên trang chủ"""
        if hasattr(self, 'listRecentActivities'):
            self.listRecentActivities.clear() # Xóa sạch giao diện cũ trước khi nạp lại
            try:
                history_list = data_io.load_json_data(HISTORY_PATH)
                for log in history_list:
                    self.listRecentActivities.addItem(log) # Thêm từng dòng lịch sử vào widget
            except Exception as e:
                print(f"Lỗi đọc file lịch sử: {e}")

    def add_history_log(self, hanh_dong_text):
        """Tạo dòng lịch sử mới kèm thời gian thực, lưu vào file và đẩy thẳng lên giao diện"""
        thoi_gian = datetime.now().strftime("%d/%m %H:%M") # Định dạng: Ngày/Tháng Giờ:Phút
        dong_lich_su = f"📌 [{thoi_gian}] {hanh_dong_text}"

        # 1. Đẩy trực tiếp lên đầu widget hiển thị trên giao diện cho dễ nhìn
        if hasattr(self, 'listRecentActivities'):
            self.listRecentActivities.insertItem(0, dong_lich_su)

        # 2. Đọc file cũ, chèn dòng mới vào đầu danh sách rồi ghi đè lại file JSON
        try:
            history_list = data_io.load_json_data(HISTORY_PATH)
        except Exception:
            history_list = []

        history_list.insert(0, dong_lich_su) # Đưa lịch sử mới nhất lên đầu file

        try:
            data_io.write_json_data(history_list, HISTORY_PATH)
        except Exception as e:
            print(f"Lỗi ghi file lịch sử: {e}")