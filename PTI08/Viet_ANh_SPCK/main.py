import sys
import os
import json
import shutil
from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import (QMessageBox, QFileDialog, QGridLayout,
                             QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton)
from PyQt6.QtCore import Qt, QSize, QTimer
from PyQt6.QtGui import QPixmap, QIcon

import matplotlib
matplotlib.use('QtAgg')
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from models.models import SneakerDatabase

USERS_FILE = "users.json"

class SneakerVaultApp(QtWidgets.QMainWindow):
    # TRỎ ĐƯỜNG DẪN ĐẾN FILE GIAO DIỆN UI TẠO BẰNG QT DESIGNER
    UI_LOCATION = os.path.join(os.path.dirname(__file__), "ui", "main_window.ui")

    def __init__(self):
        super().__init__()
        # 1. TẢI GIAO DIỆN TỪ FILE XML
        uic.loadUi(self.UI_LOCATION, self)

        # 2. KHỞI TẠO ĐỐI TƯỢNG DATABASE QUẢN LÝ LOGIC ỨNG DỤNG (TẦNG MODEL)
        self.db = SneakerDatabase()
        self.current_image_path = ""

        # 3. CHẠY CÁC HÀM SETUP GIAO DIỆN VÀ KẾT NỐI SỰ KIỆN
        self.setup_ui_components()
        self.connect_signals()
        
        # 4. CHUYỂN TỚI MÀN HÌNH ĐĂNG NHẬP LÚC MỚI MỞ APP
        self.switch_auth_page(self.page_login)
        self.init_ui_behavior()

    # =================== KHỞI TẠO ===================
    
    # THIẾT LẬP VÀ NHÚNG CÁC LAYOUT (LƯỚI THẺ, BIỂU ĐỒ) VÀO CÁC CONTAINER TRỐNG TRÊN GIAO DIỆN.
    def setup_ui_components(self):
        self.dash_charts_lay = QHBoxLayout()
        layout = self.page_dashboard.layout()
        if not layout:
            layout = QVBoxLayout(self.page_dashboard)
        layout.addLayout(self.dash_charts_lay)

        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(20)
        self.grid_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.grid_content.setLayout(self.grid_layout)

    # KHỞI TẠO TRẠNG THÁI BAN ĐẦU CỦA DỮ LIỆU KHI VỪA MỞ APP (TẢI DANH SÁCH, VẼ BIỂU ĐỒ).
    def init_ui_behavior(self):
        self.resize_timer = QTimer()
        self.resize_timer.setSingleShot(True)
        self.resize_timer.timeout.connect(self.handle_resize)

        self.refresh_table_data()
        self.update_dashboard_stats()
        self.refresh_gallery()

    # KẾT NỐI CÁC NÚT BẤM TRÊN GIAO DIỆN (CLICKED) VỚI CÁC HÀM XỬ LÝ LOGIC TƯƠNG ỨNG.
    def connect_signals(self):
        self.btn_login.clicked.connect(self.handle_login)
        self.btn_logout.clicked.connect(self.handle_logout)
        self.btn_go_to_register.clicked.connect(lambda: self.switch_auth_page(self.page_register))
        self.btn_back_to_login.clicked.connect(lambda: self.switch_auth_page(self.page_login))
        self.btn_register.clicked.connect(self.handle_register)

        self.btn_nav_dashboard.clicked.connect(lambda: self.switch_main_page(self.page_dashboard, self.btn_nav_dashboard))
        self.btn_nav_list.clicked.connect(lambda: self.switch_main_page(self.page_list, self.btn_nav_list))
        self.btn_nav_gallery.clicked.connect(lambda: self.switch_main_page(self.page_gallery, self.btn_nav_gallery))

        self.txt_search.textChanged.connect(self.refresh_table_data)
        self.cb_filter_loai.currentTextChanged.connect(self.refresh_table_data)

        self.btn_add.clicked.connect(self.add_sneaker)
        self.btn_update.clicked.connect(self.update_sneaker)
        self.btn_delete.clicked.connect(self.delete_sneaker)
        self.btn_select_image.clicked.connect(self.select_image)
        self.btn_clear.clicked.connect(self.clear_form)

    # =================== RESPONSIVE ===================
    
    # BẮT SỰ KIỆN KHI NGƯỜI DÙNG KÉO GIÃN KÍCH THƯỚC CỬA SỔ ĐỂ THAY ĐỔI LƯỚI.
    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, 'resize_timer'):
            self.resize_timer.start(200)

    # TÍNH TOÁN LẠI SỐ CỘT TỐI ĐA CÓ THỂ HIỂN THỊ DỰA TRÊN CHIỀU RỘNG HIỆN TẠI CỦA MÀN HÌNH.
    def handle_resize(self):
        if hasattr(self, 'grid_scroll_area'):
            available_width = self.grid_scroll_area.width()
            new_max_cols = max(1, (available_width + 20) // 270)
            if not hasattr(self, 'current_max_cols') or self.current_max_cols != new_max_cols:
                self.current_max_cols = new_max_cols
                self.refresh_table_data()

    # =================== CHỌN ẢNH ===================
    
    # MỞ HỘP THOẠI CHỌN ẢNH TỪ MÁY TÍNH, SAU ĐÓ COPY ẢNH ĐÓ VÀO THƯ MỤC DỰ ÁN (UI/IMAGES).
    def select_image(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Chọn ảnh giày", "", "Images (*.png *.jpg *.jpeg)")
        if file_path:
            filename = os.path.basename(file_path)
            dest_dir = os.path.join(os.path.dirname(__file__), "ui", "images")
            if not os.path.exists(dest_dir):
                os.makedirs(dest_dir)
            dest_path = os.path.join(dest_dir, filename)
            if os.path.normcase(os.path.abspath(file_path)) != os.path.normcase(os.path.abspath(dest_path)):
                shutil.copy(file_path, dest_path)
            self.current_image_path = os.path.join("ui", "images", filename)
            self.btn_select_image.setText("Đã chọn: " + filename)

    # =================== HIỂN THỊ DỮ LIỆU LÊN GIAO DIỆN ===================
    
    # LẤY ĐƯỜNG DẪN ĐẦY ĐỦ CỦA ẢNH ĐỂ HIỂN THỊ (TƯƠNG ĐỐI -> TUYỆT ĐỐI).
    def get_image_full_path(self, image_path):
        if os.path.isabs(image_path):
            return image_path
        return os.path.join(os.path.dirname(__file__), image_path)

    # LÀM MỚI GIAO DIỆN THẺ LƯỚI ICON Ở MÀN HÌNH GALLERY.
    def refresh_gallery(self):
        self.list_gallery.clear()
        self.list_gallery.setViewMode(QtWidgets.QListView.ViewMode.IconMode)
        self.list_gallery.setIconSize(QSize(220, 160))
        self.list_gallery.setGridSize(QSize(250, 260))
        self.list_gallery.setWordWrap(True)
        self.list_gallery.setSpacing(15)
        self.list_gallery.setResizeMode(QtWidgets.QListView.ResizeMode.Adjust)
        self.list_gallery.setStyleSheet("""
            QListWidget { background-color: transparent; border: none; }
            QListWidget::item { background-color: #1e1e2d; border-radius: 12px; padding: 10px; color: #fff; }
            QListWidget::item:hover { background-color: #2a2a35; border: 1px solid #00e5ff; }
        """)

        for item in self.db.sneaker_item_list:
            img_path = self.get_image_full_path(item.image_path)
            if os.path.exists(img_path):
                info = item.ten + "\nGiá: " + format(item.gia, ",") + " VND"
                list_item = QtWidgets.QListWidgetItem(info)
                pixmap = QPixmap(img_path)
                if not pixmap.isNull():
                    icon = QIcon(pixmap.scaled(220, 160, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
                    list_item.setIcon(icon)
                list_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.list_gallery.addItem(list_item)

    # XÓA LƯỚI CŨ VÀ TẢI LẠI DANH SÁCH THẺ GIÀY NGANG HÀNG FORM CRUD.
    def refresh_table_data(self):
        for i in reversed(range(self.grid_layout.count())):
            widget = self.grid_layout.itemAt(i).widget()
            if widget is not None:
                widget.setParent(None)

        search_txt = self.txt_search.text().lower()
        filter_loai = self.cb_filter_loai.currentText()
        row, col = 0, 0
        max_cols = getattr(self, 'current_max_cols', 3)

        for item in self.db.sneaker_item_list:
            if search_txt not in item.ma.lower() and search_txt not in item.ten.lower():
                continue
            if filter_loai != "Tất cả các hãng" and filter_loai != item.hang:
                continue
            card = self.create_sneaker_card(item)
            self.grid_layout.addWidget(card, row, col)
            col += 1
            if col >= max_cols:
                col = 0
                row += 1

    # TẠO MỘT WIDGET (THẺ SẢN PHẨM) GIAO DIỆN CHO TỪNG ĐÔI GIÀY ĐỂ ĐƯA VÀO LƯỚI (GRID).
    def create_sneaker_card(self, item):
        card = QFrame()
        card.setStyleSheet("""
            QFrame { background-color: #1e1e2d; border-radius: 15px; }
            QFrame:hover { border: 1px solid #00e5ff; }
        """)
        card.setFixedSize(250, 320)
        lay = QVBoxLayout(card)

        img_label = QLabel()
        img_path = self.get_image_full_path(item.image_path)
        if os.path.exists(img_path):
            pixmap = QPixmap(img_path)
            img_label.setPixmap(pixmap.scaled(230, 150, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        else:
            img_label.setText("No Image")
            img_label.setStyleSheet("color: #888;")
        img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        img_label.setFixedSize(230, 150)

        sku = QLabel("SKU: " + item.ma)
        sku.setStyleSheet("color: #00e5ff; font-size: 12px;")

        title = QLabel(item.ten)
        title.setStyleSheet("font-weight: bold; font-size: 14px; color: #fff;")
        title.setWordWrap(True)

        price = QLabel(format(item.gia, ",") + " VND")
        price.setStyleSheet("color: #ff4081; font-weight: bold; font-size: 16px;")

        btn_view = QPushButton("Edit / View")
        btn_view.setStyleSheet("""
            QPushButton { background-color: #3f3f50; color: #fff; border-radius: 8px; padding: 5px; }
            QPushButton:hover { background-color: #00e5ff; color: #000; }
        """)
        btn_view.clicked.connect(lambda checked, i=item: self.load_card_to_form(i))

        lay.addWidget(img_label)
        lay.addWidget(sku)
        lay.addWidget(title)
        lay.addWidget(price)
        lay.addWidget(btn_view)
        return card

    # TÍNH TOÁN TỔNG SỐ LƯỢNG, TỔNG GIÁ TRỊ VÀ VẼ BIỂU ĐỒ TRÒN/CỘT BẰNG MATPLOTLIB.
    def update_dashboard_stats(self):
        total_quantity = sum(item.soluong for item in self.db.sneaker_item_list)
        total_value = sum(item.gia * item.soluong for item in self.db.sneaker_item_list)

        self.lbl_total_dishes.setText(str(total_quantity) + " Đôi")
        self.lbl_avg_price.setText(format(total_value, ",") + " VNĐ")

        # XÓA BIỂU ĐỒ CŨ
        while self.dash_charts_lay.count():
            w = self.dash_charts_lay.takeAt(0).widget()
            if w:
                w.deleteLater()

        # VẼ BIỂU ĐỒ MỚI
        fig = Figure(figsize=(10, 4), facecolor='#151521')
        ax1 = fig.add_subplot(121)
        ax2 = fig.add_subplot(122)

        brand_counts = {}
        for item in self.db.sneaker_item_list:
            brand_counts[item.hang] = brand_counts.get(item.hang, 0) + item.soluong

        brands = list(brand_counts.keys())
        counts = list(brand_counts.values())

        if brands:
            ax1.pie(counts, labels=brands, autopct='%1.1f%%', textprops={'color': "w"})
            ax1.set_title("Phân bổ Hãng", color="w")
            ax2.bar(brands, counts, color='#00e5ff')
            ax2.set_title("Số lượng Tồn Kho", color="w")
            ax2.tick_params(axis='x', colors='w')
            ax2.tick_params(axis='y', colors='w')

        canvas = FigureCanvas(fig)
        self.dash_charts_lay.addWidget(canvas)

    # =================== CRUD (CONTROLLER) ===================
    
    # LOAD DỮ LIỆU TỪ THẺ SẢN PHẨM VỪA BẤM VÀO FORM CHỈNH SỬA.
    def load_card_to_form(self, item):
        self.txt_ma.setText(item.ma)
        self.txt_ten.setText(item.ten)
        index_brand = self.cb_loai.findText(item.hang)
        if index_brand >= 0:
            self.cb_loai.setCurrentIndex(index_brand)
        self.txt_size.setText(item.size)
        self.txt_nam.setText(item.nam)
        index_cond = self.cb_tinhtrang.findText(item.tinhtrang)
        if index_cond >= 0:
            self.cb_tinhtrang.setCurrentIndex(index_cond)
        self.txt_soluong.setText(str(item.soluong))
        self.txt_gia.setText(str(item.gia))
        self.current_image_path = item.image_path
        if self.current_image_path:
            self.btn_select_image.setText("Đã chọn: " + os.path.basename(self.current_image_path))
        else:
            self.btn_select_image.setText("Attach Image")

    # LẤY TOÀN BỘ DỮ LIỆU NGƯỜI DÙNG ĐANG NHẬP TRONG FORM.
    def get_form_data(self):
        gia_text = self.txt_gia.text().replace(",", "").strip()
        sl_text = self.txt_soluong.text().strip()
        return {
            "ma": self.txt_ma.text().strip().upper(),
            "ten": self.txt_ten.text().strip(),
            "hang": self.cb_loai.currentText(),
            "size": self.txt_size.text().strip(),
            "nam": self.txt_nam.text().strip(),
            "tinhtrang": self.cb_tinhtrang.currentText(),
            "soluong": int(sl_text) if sl_text else 1,
            "gia": int(gia_text) if gia_text else 0,
            "image_path": self.current_image_path
        }

    # CHỨC NĂNG THÊM GIÀY MỚI VÀO KHO.
    def add_sneaker(self):
        data = self.get_form_data()
        if not data["ma"] or not data["ten"]:
            QMessageBox.warning(self, "Thông báo", "Vui lòng nhập đầy đủ Mã SKU và Tên!")
            return
        # GỬI DỮ LIỆU XUỐNG TẦNG MODEL (SELF.DB) ĐỂ XỬ LÝ LOGIC THÊM
        if self.db.add_item(data):
            self.post_crud_update("Đã thêm giày mới thành công!")
        else:
            QMessageBox.warning(self, "Trùng mã", "Mã SKU '" + data['ma'] + "' đã tồn tại!")

    # CHỨC NĂNG SỬA THÔNG TIN GIÀY HIỆN TẠI THEO SKU.
    def update_sneaker(self):
        data = self.get_form_data()
        if not data["ma"]:
            QMessageBox.warning(self, "Thông báo", "Vui lòng nhập Mã SKU để cập nhật.")
            return
        if self.db.edit_item(data["ma"], data):
            self.post_crud_update("Đã cập nhật SKU " + data["ma"] + "!")
        else:
            QMessageBox.warning(self, "Lỗi", "Không tìm thấy mã giày '" + data["ma"] + "'!")

    # CHỨC NĂNG XÓA GIÀY KHỎI HỆ THỐNG DỰA THEO SKU.
    def delete_sneaker(self):
        ma_xoa = self.txt_ma.text().strip().upper()
        if not ma_xoa:
            QMessageBox.warning(self, "Thông báo", "Vui lòng chọn sản phẩm để xóa!")
            return
        item = self.db.get_item_by_ma(ma_xoa)
        if not item:
            QMessageBox.warning(self, "Lỗi", "Mã giày không tồn tại!")
            return
        reply = QMessageBox.question(
            self, "Xác nhận", "Bạn muốn xóa " + item.ten + "?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.db.delete_item(ma_xoa)
            self.post_crud_update("Đã xóa sản phẩm.")

    # XÓA TRẮNG TOÀN BỘ DỮ LIỆU ĐANG NHẬP TRÊN FORM CRUD.
    def clear_form(self):
        self.txt_ma.clear()
        self.txt_ten.clear()
        self.cb_loai.setCurrentIndex(0)
        self.txt_size.clear()
        self.txt_nam.clear()
        self.cb_tinhtrang.setCurrentIndex(0)
        self.txt_soluong.setText("1")
        self.txt_gia.clear()
        self.current_image_path = ""
        self.btn_select_image.setText("Attach Image")

    # TIỆN ÍCH GỌI CHUNG SAU KHI THÊM/SỬA/XÓA THÀNH CÔNG (CẬP NHẬT BẢNG, BIỂU ĐỒ, GALLERY).
    def post_crud_update(self, msg):
        self.refresh_table_data()
        self.update_dashboard_stats()
        self.refresh_gallery()
        self.clear_form()
        QMessageBox.information(self, "Thành công", msg)

    # =================== ĐĂNG NHẬP / ĐĂNG KÝ ===================
    
    # ĐỌC DANH SÁCH TÀI KHOẢN TỪ FILE USERS.JSON.
    def load_users(self):
        if not os.path.exists(USERS_FILE):
            return {}
        with open(USERS_FILE, "r") as f:
            return json.load(f)

    # GHI DANH SÁCH TÀI KHOẢN MỚI CẬP NHẬT VÀO FILE USERS.JSON.
    def save_users(self, users):
        with open(USERS_FILE, "w") as f:
            json.dump(users, f)

    # CHUYỂN ĐỔI GIAO DIỆN Ở TẦNG NGOÀI (LOGIN <-> REGISTER).
    def switch_auth_page(self, page):
        self.stackedWidget.setCurrentWidget(page)

    # CHUYỂN ĐỔI GIAO DIỆN CÁC TRANG BÊN TRONG ỨNG DỤNG (DASHBOARD, INVENTORY, GALLERY).
    def switch_main_page(self, page, button):
        self.stackedWidget.setCurrentWidget(page)
        for btn in [self.btn_nav_dashboard, self.btn_nav_list, self.btn_nav_gallery]:
            btn.setChecked(False)
        button.setChecked(True)

    # XỬ LÝ SỰ KIỆN ĐĂNG NHẬP.
    def handle_login(self):
        username = self.txt_username.text().strip()
        password = self.txt_password.text().strip()
        users = self.load_users()
        if username in users and users[username] == password:
            self.switch_main_page(self.page_dashboard, self.btn_nav_dashboard)
        else:
            QMessageBox.warning(self, "Lỗi", "Sai tên đăng nhập hoặc mật khẩu!")

    # XỬ LÝ SỰ KIỆN ĐĂNG KÝ TÀI KHOẢN MỚI.
    def handle_register(self):
        username = self.txt_reg_username.text().strip()
        password = self.txt_reg_password.text().strip()
        if not username or not password:
            QMessageBox.warning(self, "Lỗi", "Vui lòng nhập đầy đủ!")
            return
        users = self.load_users()
        if username in users:
            QMessageBox.warning(self, "Lỗi", "Tài khoản đã tồn tại!")
            return
        users[username] = password
        self.save_users(users)
        QMessageBox.information(self, "Thành công", "Đăng ký thành công!")
        self.switch_auth_page(self.page_login)

    # XỬ LÝ SỰ KIỆN ĐĂNG XUẤT, ĐẨY RA NGOÀI MÀN HÌNH ĐĂNG NHẬP VÀ XÓA TEXT CŨ.
    def handle_logout(self):
        self.switch_auth_page(self.page_login)
        self.txt_username.clear()
        self.txt_password.clear()


if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    window = SneakerVaultApp()
    window.show()
    sys.exit(app.exec())