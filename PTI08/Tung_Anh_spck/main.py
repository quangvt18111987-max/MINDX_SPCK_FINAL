import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QStackedWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QGridLayout,
    QLabel, QLineEdit, QPushButton, QToolButton, QFrame,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox, QSizePolicy, QSpacerItem, QComboBox,
    QAbstractItemView
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QPixmap, QIcon, QColor

from models.models import MedicineDatabase
from data import data_io
from widgets.dialog import AddDialog, EditDialog


# ===========================
# BẢNG MÀU
# ===========================
PRIMARY = "#0d9488"        # Teal chính
PRIMARY_DARK = "#0f766e"   # Teal đậm
PRIMARY_LIGHT = "#ccfbf1"  # Teal nhạt
ACCENT = "#f59e0b"         # Vàng cam accent
BG_DARK = "#1e293b"        # Nền sidebar tối
BG_LIGHT = "#f8fafc"       # Nền sáng
TEXT_DARK = "#1e293b"       # Text đậm
TEXT_LIGHT = "#64748b"      # Text nhạt
WHITE = "#ffffff"
DANGER = "#ef4444"
SUCCESS = "#22c55e"
WARNING = "#f59e0b"
BORDER = "#e2e8f0"


class MainWindow(QMainWindow):
    """Cửa sổ chính - Quản lý nhà thuốc"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("💊 Quản Lý Nhà Thuốc")
        self.setMinimumSize(1100, 700)
        self.resize(1200, 750)

        # Khởi tạo Database
        self.db = MedicineDatabase()
        self.db.load_data()

        # Biến trạng thái
        self.current_user = None

        # Xây dựng giao diện
        self.setup_ui()
        self.apply_global_style()

        # Bắt đầu ở trang đăng nhập
        self.stackedWidget.setCurrentIndex(0)
        self.sidebar.hide()

    # ===========================
    # XÂY DỰNG GIAO DIỆN
    # ===========================

    def setup_ui(self):
        """Xây dựng toàn bộ giao diện"""
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # --- Sidebar ---
        self.sidebar = self.create_sidebar()
        main_layout.addWidget(self.sidebar)

        # --- Stacked Widget (các trang) ---
        self.stackedWidget = QStackedWidget()

        # Page 0: Đăng nhập
        self.page_login = self.create_login_page()
        self.stackedWidget.addWidget(self.page_login)

        # Page 1: Đăng ký
        self.page_register = self.create_register_page()
        self.stackedWidget.addWidget(self.page_register)

        # Page 2: Trang chủ
        self.page_home = self.create_home_page()
        self.stackedWidget.addWidget(self.page_home)

        # Page 3: Quản lý kho (CRUD)
        self.page_inventory = self.create_inventory_page()
        self.stackedWidget.addWidget(self.page_inventory)

        # Page 4: Tìm kiếm
        self.page_search = self.create_search_page()
        self.stackedWidget.addWidget(self.page_search)

        main_layout.addWidget(self.stackedWidget, 1)

    # ===========================
    # SIDEBAR
    # ===========================

    def create_sidebar(self):
        """Tạo sidebar điều hướng"""
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Logo / Header
        header = QFrame()
        header.setObjectName("sidebarHeader")
        header.setFixedHeight(80)
        header_layout = QVBoxLayout(header)
        header_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo = QLabel("💊 Nhà Thuốc")
        logo.setObjectName("logoLabel")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(logo)
        layout.addWidget(header)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setObjectName("separator")
        layout.addWidget(sep)

        # Navigation buttons
        self.btn_nav_home = self.create_nav_button("🏠", "Trang chủ")
        self.btn_nav_home.clicked.connect(lambda: self.switch_page(2))
        layout.addWidget(self.btn_nav_home)

        self.btn_nav_inventory = self.create_nav_button("📦", "Quản lý kho")
        self.btn_nav_inventory.clicked.connect(lambda: self.switch_page(3))
        layout.addWidget(self.btn_nav_inventory)

        self.btn_nav_search = self.create_nav_button("🔍", "Tìm kiếm")
        self.btn_nav_search.clicked.connect(lambda: self.switch_page(4))
        layout.addWidget(self.btn_nav_search)

        # Spacer
        layout.addSpacerItem(QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))

        # User info
        self.user_label = QLabel("👤 admin")
        self.user_label.setObjectName("userLabel")
        self.user_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.user_label)

        # Logout button
        self.btn_logout = self.create_nav_button("🚪", "Đăng xuất")
        self.btn_logout.setObjectName("logoutButton")
        self.btn_logout.clicked.connect(self.handle_logout)
        layout.addWidget(self.btn_logout)

        layout.addSpacing(10)

        return sidebar

    def create_nav_button(self, icon_text, text):
        """Tạo nút điều hướng sidebar"""
        btn = QPushButton(f"  {icon_text}  {text}")
        btn.setObjectName("navButton")
        btn.setFixedHeight(48)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setCheckable(True)
        btn.setAutoExclusive(True)
        return btn

    # ===========================
    # TRANG ĐĂNG NHẬP (Page 0)
    # ===========================

    def create_login_page(self):
        """Tạo trang đăng nhập"""
        page = QWidget()
        page.setObjectName("loginPage")
        outer = QHBoxLayout(page)
        outer.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Card đăng nhập
        card = QFrame()
        card.setObjectName("authCard")
        card.setFixedSize(420, 480)
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(16)
        card_layout.setContentsMargins(40, 35, 40, 35)

        # Icon + Tiêu đề
        icon = QLabel("💊")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setStyleSheet("font-size: 48px;")
        card_layout.addWidget(icon)

        title = QLabel("Đăng Nhập")
        title.setObjectName("authTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(title)

        subtitle = QLabel("Hệ thống quản lý nhà thuốc")
        subtitle.setObjectName("authSubtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(subtitle)

        card_layout.addSpacing(10)

        # Username
        lbl_user = QLabel("Tên đăng nhập")
        lbl_user.setObjectName("inputLabel")
        card_layout.addWidget(lbl_user)
        self.txt_login_user = QLineEdit()
        self.txt_login_user.setPlaceholderText("Nhập tên đăng nhập...")
        self.txt_login_user.setObjectName("authInput")
        card_layout.addWidget(self.txt_login_user)

        # Password
        lbl_pass = QLabel("Mật khẩu")
        lbl_pass.setObjectName("inputLabel")
        card_layout.addWidget(lbl_pass)
        self.txt_login_pass = QLineEdit()
        self.txt_login_pass.setPlaceholderText("Nhập mật khẩu...")
        self.txt_login_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.txt_login_pass.setObjectName("authInput")
        self.txt_login_pass.returnPressed.connect(self.handle_login)
        card_layout.addWidget(self.txt_login_pass)

        # Thông báo lỗi
        self.lbl_login_msg = QLabel("")
        self.lbl_login_msg.setObjectName("errorLabel")
        self.lbl_login_msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_login_msg.setWordWrap(True)
        card_layout.addWidget(self.lbl_login_msg)

        # Nút đăng nhập
        self.btn_login_submit = QPushButton("Đăng nhập")
        self.btn_login_submit.setObjectName("primaryButton")
        self.btn_login_submit.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_login_submit.setFixedHeight(42)
        self.btn_login_submit.clicked.connect(self.handle_login)
        card_layout.addWidget(self.btn_login_submit)

        # Link đăng ký
        link_layout = QHBoxLayout()
        link_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl = QLabel("Chưa có tài khoản?")
        lbl.setObjectName("linkText")
        link_layout.addWidget(lbl)
        btn_to_register = QPushButton("Đăng ký ngay")
        btn_to_register.setObjectName("linkButton")
        btn_to_register.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_to_register.clicked.connect(lambda: self.stackedWidget.setCurrentIndex(1))
        link_layout.addWidget(btn_to_register)
        card_layout.addLayout(link_layout)

        outer.addWidget(card)
        return page

    # ===========================
    # TRANG ĐĂNG KÝ (Page 1)
    # ===========================

    def create_register_page(self):
        """Tạo trang đăng ký"""
        page = QWidget()
        page.setObjectName("registerPage")
        outer = QHBoxLayout(page)
        outer.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = QFrame()
        card.setObjectName("authCard")
        card.setFixedSize(420, 520)
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(14)
        card_layout.setContentsMargins(40, 30, 40, 30)

        # Icon + Tiêu đề
        icon = QLabel("📝")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setStyleSheet("font-size: 42px;")
        card_layout.addWidget(icon)

        title = QLabel("Đăng Ký Tài Khoản")
        title.setObjectName("authTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(title)

        card_layout.addSpacing(6)

        # Username
        lbl = QLabel("Tên đăng nhập")
        lbl.setObjectName("inputLabel")
        card_layout.addWidget(lbl)
        self.txt_reg_user = QLineEdit()
        self.txt_reg_user.setPlaceholderText("Nhập tên đăng nhập...")
        self.txt_reg_user.setObjectName("authInput")
        card_layout.addWidget(self.txt_reg_user)

        # Password
        lbl = QLabel("Mật khẩu")
        lbl.setObjectName("inputLabel")
        card_layout.addWidget(lbl)
        self.txt_reg_pass = QLineEdit()
        self.txt_reg_pass.setPlaceholderText("Nhập mật khẩu...")
        self.txt_reg_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.txt_reg_pass.setObjectName("authInput")
        card_layout.addWidget(self.txt_reg_pass)

        # Confirm Password
        lbl = QLabel("Xác nhận mật khẩu")
        lbl.setObjectName("inputLabel")
        card_layout.addWidget(lbl)
        self.txt_reg_confirm = QLineEdit()
        self.txt_reg_confirm.setPlaceholderText("Nhập lại mật khẩu...")
        self.txt_reg_confirm.setEchoMode(QLineEdit.EchoMode.Password)
        self.txt_reg_confirm.setObjectName("authInput")
        self.txt_reg_confirm.returnPressed.connect(self.handle_register)
        card_layout.addWidget(self.txt_reg_confirm)

        # Thông báo
        self.lbl_reg_msg = QLabel("")
        self.lbl_reg_msg.setObjectName("errorLabel")
        self.lbl_reg_msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_reg_msg.setWordWrap(True)
        card_layout.addWidget(self.lbl_reg_msg)

        # Nút đăng ký
        btn_register = QPushButton("Đăng ký")
        btn_register.setObjectName("primaryButton")
        btn_register.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_register.setFixedHeight(42)
        btn_register.clicked.connect(self.handle_register)
        card_layout.addWidget(btn_register)

        # Link đăng nhập
        link_layout = QHBoxLayout()
        link_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl = QLabel("Đã có tài khoản?")
        lbl.setObjectName("linkText")
        link_layout.addWidget(lbl)
        btn_to_login = QPushButton("Đăng nhập")
        btn_to_login.setObjectName("linkButton")
        btn_to_login.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_to_login.clicked.connect(lambda: self.stackedWidget.setCurrentIndex(0))
        link_layout.addWidget(btn_to_login)
        card_layout.addLayout(link_layout)

        outer.addWidget(card)
        return page

    # ===========================
    # TRANG CHỦ (Page 2)
    # ===========================

    def create_home_page(self):
        """Tạo trang chủ - Dashboard"""
        page = QWidget()
        page.setObjectName("homePage")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(20)

        # Header
        header = QLabel("📊 Tổng Quan Nhà Thuốc")
        header.setObjectName("pageTitle")
        layout.addWidget(header)

        # Stat Cards
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(16)

        self.stat_total = self.create_stat_card("📦", "Tổng loại thuốc", "0", PRIMARY)
        stats_layout.addWidget(self.stat_total)

        self.stat_stock = self.create_stat_card("🏪", "Tổng tồn kho", "0", "#3b82f6")
        stats_layout.addWidget(self.stat_stock)

        self.stat_low = self.create_stat_card("⚠️", "Sắp hết hàng", "0", WARNING)
        stats_layout.addWidget(self.stat_low)

        self.stat_expiring = self.create_stat_card("⏰", "Sắp hết hạn", "0", DANGER)
        stats_layout.addWidget(self.stat_expiring)

        layout.addLayout(stats_layout)

        # Bảng thuốc sắp hết hàng
        section_low = QLabel("⚠️ Thuốc sắp hết hàng (≤ 20)")
        section_low.setObjectName("sectionTitle")
        layout.addWidget(section_low)

        self.table_low_stock = QTableWidget()
        self.table_low_stock.setObjectName("dataTable")
        self.table_low_stock.setColumnCount(4)
        self.table_low_stock.setHorizontalHeaderLabels(["Tên thuốc", "Nhóm điều trị", "Tồn kho", "Hạn sử dụng"])
        self.table_low_stock.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table_low_stock.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table_low_stock.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table_low_stock.setAlternatingRowColors(True)
        layout.addWidget(self.table_low_stock)

        layout.addStretch()
        return page

    def create_stat_card(self, icon, title, value, color):
        """Tạo card thống kê"""
        card = QFrame()
        card.setObjectName("statCard")
        card.setStyleSheet(f"""
            QFrame#statCard {{
                background: {WHITE};
                border-radius: 12px;
                border-left: 4px solid {color};
                padding: 16px;
            }}
        """)
        card.setMinimumHeight(110)

        layout = QVBoxLayout(card)
        layout.setSpacing(6)

        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet("font-size: 28px;")
        layout.addWidget(icon_lbl)

        title_lbl = QLabel(title)
        title_lbl.setStyleSheet(f"color: {TEXT_LIGHT}; font-size: 12px;")
        layout.addWidget(title_lbl)

        value_lbl = QLabel(value)
        value_lbl.setObjectName("statValue")
        value_lbl.setStyleSheet(f"color: {color}; font-size: 28px; font-weight: bold;")
        layout.addWidget(value_lbl)

        # Lưu reference để cập nhật sau
        card.value_label = value_lbl

        return card

    # ===========================
    # TRANG QUẢN LÝ KHO (Page 3)
    # ===========================

    def create_inventory_page(self):
        """Tạo trang quản lý kho thuốc - CRUD"""
        page = QWidget()
        page.setObjectName("inventoryPage")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(16)

        # Header
        header_layout = QHBoxLayout()
        title = QLabel("📦 Quản Lý Kho Thuốc")
        title.setObjectName("pageTitle")
        header_layout.addWidget(title)
        header_layout.addStretch()

        # Nút CRUD
        self.btn_add = QPushButton("➕ Thêm thuốc")
        self.btn_add.setObjectName("addButton")
        self.btn_add.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_add.setFixedHeight(38)
        self.btn_add.clicked.connect(self.add_medicine)
        header_layout.addWidget(self.btn_add)

        self.btn_edit = QPushButton("✏️ Sửa")
        self.btn_edit.setObjectName("editButton")
        self.btn_edit.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_edit.setFixedHeight(38)
        self.btn_edit.clicked.connect(self.edit_medicine)
        header_layout.addWidget(self.btn_edit)

        self.btn_delete = QPushButton("🗑️ Xóa")
        self.btn_delete.setObjectName("deleteButton")
        self.btn_delete.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_delete.setFixedHeight(38)
        self.btn_delete.clicked.connect(self.delete_medicine)
        header_layout.addWidget(self.btn_delete)

        layout.addLayout(header_layout)

        # Thanh tìm kiếm + sắp xếp
        filter_layout = QHBoxLayout()

        self.txt_inv_search = QLineEdit()
        self.txt_inv_search.setPlaceholderText("🔍 Tìm kiếm thuốc theo tên...")
        self.txt_inv_search.setObjectName("searchInput")
        self.txt_inv_search.setFixedHeight(38)
        self.txt_inv_search.textChanged.connect(self.filter_inventory_table)
        filter_layout.addWidget(self.txt_inv_search, 1)

        self.cmb_sort = QComboBox()
        self.cmb_sort.setObjectName("sortCombo")
        self.cmb_sort.addItems([
            "Sắp xếp: Mặc định",
            "Tên A → Z",
            "Giá: Thấp → Cao",
            "Giá: Cao → Thấp",
            "Tồn kho: Ít → Nhiều",
            "Hạn sử dụng: Gần nhất"
        ])
        self.cmb_sort.setFixedHeight(38)
        self.cmb_sort.setFixedWidth(200)
        self.cmb_sort.currentIndexChanged.connect(self.sort_inventory)
        filter_layout.addWidget(self.cmb_sort)

        layout.addLayout(filter_layout)

        # Bảng dữ liệu
        self.table_inventory = QTableWidget()
        self.table_inventory.setObjectName("dataTable")
        self.table_inventory.setColumnCount(7)
        self.table_inventory.setHorizontalHeaderLabels([
            "ID", "Tên thuốc", "Nhóm điều trị", "Hạn SD", "Đơn giá", "Tồn kho", "Mô tả"
        ])

        # Cấu hình bảng
        header = self.table_inventory.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Stretch)
        self.table_inventory.setColumnWidth(0, 50)

        self.table_inventory.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table_inventory.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table_inventory.setAlternatingRowColors(True)
        self.table_inventory.verticalHeader().setVisible(False)

        layout.addWidget(self.table_inventory, 1)

        # Status bar
        self.lbl_inv_status = QLabel("Tổng: 0 loại thuốc")
        self.lbl_inv_status.setObjectName("statusLabel")
        layout.addWidget(self.lbl_inv_status)

        return page

    # ===========================
    # TRANG TÌM KIẾM (Page 4)
    # ===========================

    def create_search_page(self):
        """Tạo trang tìm kiếm nhanh"""
        page = QWidget()
        page.setObjectName("searchPage")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(16)

        # Header
        title = QLabel("🔍 Tìm Kiếm Thuốc")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        # Search bar
        search_layout = QHBoxLayout()

        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("Nhập tên thuốc hoặc nhóm điều trị...")
        self.txt_search.setObjectName("searchInput")
        self.txt_search.setFixedHeight(45)
        self.txt_search.returnPressed.connect(self.perform_search)
        search_layout.addWidget(self.txt_search, 1)

        btn_search = QPushButton("🔍 Tìm kiếm")
        btn_search.setObjectName("primaryButton")
        btn_search.setFixedHeight(45)
        btn_search.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_search.clicked.connect(self.perform_search)
        search_layout.addWidget(btn_search)

        layout.addLayout(search_layout)

        # Kết quả
        self.lbl_search_result = QLabel("")
        self.lbl_search_result.setObjectName("statusLabel")
        layout.addWidget(self.lbl_search_result)

        # Bảng kết quả tìm kiếm
        self.table_search = QTableWidget()
        self.table_search.setObjectName("dataTable")
        self.table_search.setColumnCount(7)
        self.table_search.setHorizontalHeaderLabels([
            "ID", "Tên thuốc", "Nhóm điều trị", "Hạn SD", "Đơn giá", "Tồn kho", "Mô tả"
        ])
        header = self.table_search.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Stretch)
        self.table_search.setColumnWidth(0, 50)
        self.table_search.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table_search.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table_search.setAlternatingRowColors(True)
        self.table_search.verticalHeader().setVisible(False)
        layout.addWidget(self.table_search, 1)

        # Chi tiết thuốc (hiển thị khi chọn 1 kết quả)
        self.detail_frame = QFrame()
        self.detail_frame.setObjectName("detailFrame")
        self.detail_frame.hide()
        detail_layout = QHBoxLayout(self.detail_frame)

        self.detail_image = QLabel()
        self.detail_image.setFixedSize(120, 120)
        self.detail_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.detail_image.setStyleSheet(f"background: {BG_LIGHT}; border-radius: 8px; border: 1px solid {BORDER};")
        detail_layout.addWidget(self.detail_image)

        detail_info = QVBoxLayout()
        self.detail_name = QLabel()
        self.detail_name.setObjectName("detailName")
        detail_info.addWidget(self.detail_name)
        self.detail_info_text = QLabel()
        self.detail_info_text.setObjectName("detailInfo")
        self.detail_info_text.setWordWrap(True)
        detail_info.addWidget(self.detail_info_text)
        detail_layout.addLayout(detail_info, 1)

        layout.addWidget(self.detail_frame)

        # Kết nối sự kiện click bảng để hiển thị chi tiết
        self.table_search.cellClicked.connect(self.show_search_detail)

        return page

    # ===========================
    # XỬ LÝ ĐĂNG NHẬP / ĐĂNG KÝ
    # ===========================

    def handle_login(self):
        """Xử lý đăng nhập"""
        username = self.txt_login_user.text().strip()
        password = self.txt_login_pass.text().strip()

        if not username or not password:
            self.lbl_login_msg.setText("⚠️ Vui lòng nhập đầy đủ thông tin!")
            self.lbl_login_msg.setStyleSheet(f"color: {DANGER};")
            return

        accounts = data_io.load_accounts()

        if username in accounts and accounts[username]["password"] == password:
            self.current_user = username
            self.lbl_login_msg.setText("")
            self.user_label.setText(f"👤 {username}")
            self.sidebar.show()
            self.switch_page(2)  # Vào trang chủ
            self.update_dashboard()
            self.load_inventory_table()

            # Reset form
            self.txt_login_user.clear()
            self.txt_login_pass.clear()
        else:
            self.lbl_login_msg.setText("❌ Sai tài khoản hoặc mật khẩu!")
            self.lbl_login_msg.setStyleSheet(f"color: {DANGER};")

    def handle_register(self):
        """Xử lý đăng ký"""
        username = self.txt_reg_user.text().strip()
        password = self.txt_reg_pass.text().strip()
        confirm = self.txt_reg_confirm.text().strip()

        if not username or not password or not confirm:
            self.lbl_reg_msg.setText("⚠️ Vui lòng nhập đầy đủ thông tin!")
            self.lbl_reg_msg.setStyleSheet(f"color: {DANGER};")
            return

        if len(password) < 4:
            self.lbl_reg_msg.setText("⚠️ Mật khẩu phải có ít nhất 4 ký tự!")
            self.lbl_reg_msg.setStyleSheet(f"color: {DANGER};")
            return

        if password != confirm:
            self.lbl_reg_msg.setText("❌ Mật khẩu không khớp!")
            self.lbl_reg_msg.setStyleSheet(f"color: {DANGER};")
            return

        accounts = data_io.load_accounts()

        if username in accounts:
            self.lbl_reg_msg.setText("❌ Tên đăng nhập đã tồn tại!")
            self.lbl_reg_msg.setStyleSheet(f"color: {DANGER};")
            return

        # Lưu tài khoản
        accounts[username] = {"password": password}
        data_io.save_accounts(accounts)

        self.lbl_reg_msg.setText("✅ Đăng ký thành công!")
        self.lbl_reg_msg.setStyleSheet(f"color: {SUCCESS};")

        # Clear form
        self.txt_reg_user.clear()
        self.txt_reg_pass.clear()
        self.txt_reg_confirm.clear()

        # Quay về login sau 1 giây
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(1000, lambda: self.stackedWidget.setCurrentIndex(0))

    def handle_logout(self):
        """Xử lý đăng xuất"""
        self.current_user = None
        self.sidebar.hide()
        self.stackedWidget.setCurrentIndex(0)

    # ===========================
    # ĐIỀU HƯỚNG
    # ===========================

    def switch_page(self, index):
        """Chuyển trang và cập nhật trạng thái nút"""
        self.stackedWidget.setCurrentIndex(index)

        # Reset trạng thái nút
        self.btn_nav_home.setChecked(index == 2)
        self.btn_nav_inventory.setChecked(index == 3)
        self.btn_nav_search.setChecked(index == 4)

        # Refresh dữ liệu khi chuyển trang
        if index == 2:
            self.update_dashboard()
        elif index == 3:
            self.load_inventory_table()

    # ===========================
    # DASHBOARD
    # ===========================

    def update_dashboard(self):
        """Cập nhật thống kê trang chủ"""
        total = self.db.get_total_items()
        stock = self.db.get_total_stock()
        low = len(self.db.get_low_stock_items())
        expiring = len(self.db.get_expiring_soon())

        self.stat_total.value_label.setText(str(total))
        self.stat_stock.value_label.setText(str(stock))
        self.stat_low.value_label.setText(str(low))
        self.stat_expiring.value_label.setText(str(expiring))

        # Bảng thuốc sắp hết hàng
        low_items = self.db.get_low_stock_items()
        self.table_low_stock.setRowCount(len(low_items))
        for row, item in enumerate(low_items):
            self.table_low_stock.setItem(row, 0, QTableWidgetItem(item.tenthuoc))
            self.table_low_stock.setItem(row, 1, QTableWidgetItem(item.nhomdieutri))

            stock_item = QTableWidgetItem(str(item.khocon))
            if item.khocon <= 10:
                stock_item.setForeground(QColor(DANGER))
            else:
                stock_item.setForeground(QColor(WARNING))
            stock_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table_low_stock.setItem(row, 2, stock_item)

            self.table_low_stock.setItem(row, 3, QTableWidgetItem(item.hansudung))

    # ===========================
    # QUẢN LÝ KHO - CRUD
    # ===========================

    def load_inventory_table(self):
        """Load danh sách thuốc vào bảng"""
        items = self.db.medicine_list
        self.table_inventory.setRowCount(len(items))

        for row, item in enumerate(items):
            self.table_inventory.setItem(row, 0, QTableWidgetItem(str(item.id)))
            self.table_inventory.setItem(row, 1, QTableWidgetItem(item.tenthuoc))
            self.table_inventory.setItem(row, 2, QTableWidgetItem(item.nhomdieutri))
            self.table_inventory.setItem(row, 3, QTableWidgetItem(item.hansudung))

            # Đơn giá - format tiền
            price_text = f"{int(item.dongia):,} đ".replace(",", ".")
            price_item = QTableWidgetItem(price_text)
            price_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table_inventory.setItem(row, 4, price_item)

            # Tồn kho - highlight nếu thấp
            stock_item = QTableWidgetItem(str(item.khocon))
            stock_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if item.khocon <= 10:
                stock_item.setForeground(QColor(DANGER))
                stock_item.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            elif item.khocon <= 20:
                stock_item.setForeground(QColor(WARNING))
            self.table_inventory.setItem(row, 5, stock_item)

            self.table_inventory.setItem(row, 6, QTableWidgetItem(item.mota))

        self.lbl_inv_status.setText(f"Tổng: {len(items)} loại thuốc  |  Tồn kho: {self.db.get_total_stock()} hộp/vỉ")

    def filter_inventory_table(self, keyword):
        """Lọc bảng theo từ khóa"""
        if not keyword:
            self.load_inventory_table()
            return

        results = self.db.search_by_name(keyword)
        self.table_inventory.setRowCount(len(results))

        for row, item in enumerate(results):
            self.table_inventory.setItem(row, 0, QTableWidgetItem(str(item.id)))
            self.table_inventory.setItem(row, 1, QTableWidgetItem(item.tenthuoc))
            self.table_inventory.setItem(row, 2, QTableWidgetItem(item.nhomdieutri))
            self.table_inventory.setItem(row, 3, QTableWidgetItem(item.hansudung))

            price_text = f"{int(item.dongia):,} đ".replace(",", ".")
            price_item = QTableWidgetItem(price_text)
            price_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table_inventory.setItem(row, 4, price_item)

            stock_item = QTableWidgetItem(str(item.khocon))
            stock_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if item.khocon <= 10:
                stock_item.setForeground(QColor(DANGER))
            elif item.khocon <= 20:
                stock_item.setForeground(QColor(WARNING))
            self.table_inventory.setItem(row, 5, stock_item)

            self.table_inventory.setItem(row, 6, QTableWidgetItem(item.mota))

        self.lbl_inv_status.setText(f"Tìm thấy: {len(results)} kết quả")

    def sort_inventory(self, index):
        """Sắp xếp bảng"""
        if index == 0:
            self.db.medicine_dict_data = data_io.load_json_data()
            self.db.load_data()
        elif index == 1:
            self.db.sort_by_name()
        elif index == 2:
            self.db.sort_by_price(reverse=False)
        elif index == 3:
            self.db.sort_by_price(reverse=True)
        elif index == 4:
            self.db.sort_by_stock()
        elif index == 5:
            self.db.sort_by_expiry()

        self.load_inventory_table()

    def add_medicine(self):
        """Thêm thuốc mới qua dialog"""
        dialog = AddDialog(self)
        if dialog.exec():
            data = dialog.return_input_fields()
            self.db.add_item(data)
            self.load_inventory_table()
            self.update_dashboard()
            QMessageBox.information(self, "Thành công", f"Đã thêm thuốc: {data['tenthuoc']}")

    def edit_medicine(self):
        """Sửa thuốc được chọn"""
        row = self.table_inventory.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Chọn thuốc", "Vui lòng chọn một thuốc để sửa!")
            return

        item_id = int(self.table_inventory.item(row, 0).text())
        item = self.db.get_item_by_id(item_id)
        if not item:
            QMessageBox.warning(self, "Lỗi", "Không tìm thấy thuốc!")
            return

        dialog = EditDialog(item, self)
        if dialog.exec():
            new_data = dialog.return_input_fields()
            self.db.edit_item_by_id(item_id, new_data)
            self.load_inventory_table()
            self.update_dashboard()
            QMessageBox.information(self, "Thành công", f"Đã cập nhật thuốc: {new_data['tenthuoc']}")

    def delete_medicine(self):
        """Xóa thuốc được chọn"""
        row = self.table_inventory.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Chọn thuốc", "Vui lòng chọn một thuốc để xóa!")
            return

        item_id = int(self.table_inventory.item(row, 0).text())
        item_name = self.table_inventory.item(row, 1).text()

        reply = QMessageBox.question(
            self, "Xác nhận xóa",
            f"Bạn có chắc muốn xóa thuốc:\n\n「{item_name}」?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.db.delete_item_by_id(item_id)
            self.load_inventory_table()
            self.update_dashboard()
            QMessageBox.information(self, "Đã xóa", f"Đã xóa thuốc: {item_name}")

    # ===========================
    # TÌM KIẾM
    # ===========================

    def perform_search(self):
        """Tìm kiếm thuốc"""
        keyword = self.txt_search.text().strip()
        if not keyword:
            QMessageBox.information(self, "Tìm kiếm", "Vui lòng nhập từ khóa tìm kiếm!")
            return

        # Tìm theo tên + nhóm điều trị
        results_name = self.db.search_by_name(keyword)
        results_group = self.db.search_by_group(keyword)

        # Gộp kết quả, loại trùng
        seen_ids = set()
        results = []
        for item in results_name + results_group:
            if item.id not in seen_ids:
                results.append(item)
                seen_ids.add(item.id)

        self.lbl_search_result.setText(f"Tìm thấy {len(results)} kết quả cho \"{keyword}\"")

        # Hiển thị
        self.table_search.setRowCount(len(results))
        for row, item in enumerate(results):
            self.table_search.setItem(row, 0, QTableWidgetItem(str(item.id)))
            self.table_search.setItem(row, 1, QTableWidgetItem(item.tenthuoc))
            self.table_search.setItem(row, 2, QTableWidgetItem(item.nhomdieutri))
            self.table_search.setItem(row, 3, QTableWidgetItem(item.hansudung))

            price_text = f"{int(item.dongia):,} đ".replace(",", ".")
            price_item = QTableWidgetItem(price_text)
            price_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table_search.setItem(row, 4, price_item)

            stock_item = QTableWidgetItem(str(item.khocon))
            stock_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table_search.setItem(row, 5, stock_item)

            self.table_search.setItem(row, 6, QTableWidgetItem(item.mota))

        self.detail_frame.hide()

    def show_search_detail(self, row, col):
        """Hiển thị chi tiết thuốc khi click vào kết quả tìm kiếm"""
        item_id = int(self.table_search.item(row, 0).text())
        item = self.db.get_item_by_id(item_id)
        if not item:
            return

        self.detail_name.setText(f"💊 {item.tenthuoc}")

        info_text = (
            f"<b>Nhóm điều trị:</b> {item.nhomdieutri}<br>"
            f"<b>Đơn giá:</b> {int(item.dongia):,} VNĐ<br>"
            f"<b>Tồn kho:</b> {item.khocon} hộp/vỉ<br>"
            f"<b>Hạn sử dụng:</b> {item.hansudung}<br>"
            f"<b>Mô tả:</b> {item.mota}"
        )
        self.detail_info_text.setText(info_text)

        # Hiển thị ảnh
        if item.image and os.path.exists(item.image):
            pixmap = QPixmap(item.image)
            self.detail_image.setPixmap(
                pixmap.scaled(110, 110, Qt.AspectRatioMode.KeepAspectRatio,
                              Qt.TransformationMode.SmoothTransformation)
            )
        else:
            self.detail_image.setText("💊")
            self.detail_image.setStyleSheet(
                f"background: {PRIMARY_LIGHT}; border-radius: 8px; "
                f"font-size: 40px; border: 1px solid {BORDER};"
            )

        self.detail_frame.show()

    # ===========================
    # STYLE TOÀN CỤC
    # ===========================

    def apply_global_style(self):
        """Áp dụng stylesheet toàn cục"""
        self.setStyleSheet(f"""
            /* ===== GLOBAL ===== */
            QMainWindow {{
                background: {BG_LIGHT};
                font-family: 'Segoe UI', Arial, sans-serif;
            }}

            /* ===== SIDEBAR ===== */
            QFrame#sidebar {{
                background: {BG_DARK};
                border: none;
            }}
            QFrame#sidebarHeader {{
                background: {PRIMARY_DARK};
            }}
            QLabel#logoLabel {{
                color: {WHITE};
                font-size: 20px;
                font-weight: bold;
            }}
            QFrame#separator {{
                border: none;
                background: rgba(255,255,255,0.1);
                max-height: 1px;
            }}
            QPushButton#navButton {{
                background: transparent;
                color: rgba(255,255,255,0.7);
                border: none;
                text-align: left;
                padding: 0 20px;
                font-size: 14px;
                border-left: 3px solid transparent;
            }}
            QPushButton#navButton:hover {{
                background: rgba(255,255,255,0.08);
                color: {WHITE};
            }}
            QPushButton#navButton:checked {{
                background: rgba(13,148,136,0.25);
                color: {WHITE};
                border-left: 3px solid {PRIMARY};
                font-weight: bold;
            }}
            QLabel#userLabel {{
                color: rgba(255,255,255,0.6);
                font-size: 13px;
                padding: 8px;
            }}
            QPushButton#logoutButton {{
                color: rgba(255,255,255,0.5);
                border-left: 3px solid transparent;
            }}
            QPushButton#logoutButton:hover {{
                background: rgba(239,68,68,0.2);
                color: {DANGER};
            }}

            /* ===== AUTH PAGES ===== */
            QWidget#loginPage, QWidget#registerPage {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {PRIMARY_DARK}, stop:0.5 {PRIMARY}, stop:1 #2dd4bf);
            }}
            QFrame#authCard {{
                background: {WHITE};
                border-radius: 16px;
                border: 1px solid rgba(0,0,0,0.05);
            }}
            QLabel#authTitle {{
                font-size: 24px;
                font-weight: bold;
                color: {TEXT_DARK};
            }}
            QLabel#authSubtitle {{
                font-size: 13px;
                color: {TEXT_LIGHT};
            }}
            QLabel#inputLabel {{
                font-size: 13px;
                font-weight: 600;
                color: {TEXT_DARK};
                margin-top: 2px;
            }}
            QLineEdit#authInput {{
                padding: 10px 14px;
                border: 1.5px solid {BORDER};
                border-radius: 8px;
                font-size: 14px;
                background: {BG_LIGHT};
            }}
            QLineEdit#authInput:focus {{
                border-color: {PRIMARY};
                background: {WHITE};
            }}
            QLabel#errorLabel {{
                font-size: 12px;
                min-height: 18px;
            }}
            QPushButton#primaryButton {{
                background: {PRIMARY};
                color: {WHITE};
                border: none;
                border-radius: 8px;
                font-size: 15px;
                font-weight: bold;
                padding: 10px;
            }}
            QPushButton#primaryButton:hover {{
                background: {PRIMARY_DARK};
            }}
            QPushButton#primaryButton:pressed {{
                background: #115e59;
            }}
            QLabel#linkText {{
                font-size: 13px;
                color: {TEXT_LIGHT};
            }}
            QPushButton#linkButton {{
                background: transparent;
                border: none;
                color: {PRIMARY};
                font-size: 13px;
                font-weight: bold;
                padding: 0;
            }}
            QPushButton#linkButton:hover {{
                color: {PRIMARY_DARK};
                text-decoration: underline;
            }}

            /* ===== PAGES ===== */
            QWidget#homePage, QWidget#inventoryPage, QWidget#searchPage {{
                background: {BG_LIGHT};
            }}
            QLabel#pageTitle {{
                font-size: 22px;
                font-weight: bold;
                color: {TEXT_DARK};
            }}
            QLabel#sectionTitle {{
                font-size: 16px;
                font-weight: 600;
                color: {TEXT_DARK};
                margin-top: 8px;
            }}

            /* ===== TABLES ===== */
            QTableWidget#dataTable {{
                background: {WHITE};
                border: 1px solid {BORDER};
                border-radius: 8px;
                gridline-color: {BORDER};
                font-size: 13px;
            }}
            QTableWidget#dataTable::item {{
                padding: 6px 10px;
            }}
            QTableWidget#dataTable::item:selected {{
                background: {PRIMARY_LIGHT};
                color: {TEXT_DARK};
            }}
            QHeaderView::section {{
                background: {BG_DARK};
                color: {WHITE};
                font-weight: bold;
                font-size: 12px;
                padding: 8px 10px;
                border: none;
                border-right: 1px solid rgba(255,255,255,0.1);
            }}
            QTableWidget#dataTable::item:alternate {{
                background: #f1f5f9;
            }}

            /* ===== BUTTONS ===== */
            QPushButton#addButton {{
                background: {PRIMARY};
                color: {WHITE};
                border: none;
                border-radius: 8px;
                padding: 8px 18px;
                font-weight: bold;
                font-size: 13px;
            }}
            QPushButton#addButton:hover {{
                background: {PRIMARY_DARK};
            }}
            QPushButton#editButton {{
                background: #3b82f6;
                color: {WHITE};
                border: none;
                border-radius: 8px;
                padding: 8px 18px;
                font-weight: bold;
                font-size: 13px;
            }}
            QPushButton#editButton:hover {{
                background: #2563eb;
            }}
            QPushButton#deleteButton {{
                background: {DANGER};
                color: {WHITE};
                border: none;
                border-radius: 8px;
                padding: 8px 18px;
                font-weight: bold;
                font-size: 13px;
            }}
            QPushButton#deleteButton:hover {{
                background: #dc2626;
            }}

            /* ===== SEARCH ===== */
            QLineEdit#searchInput {{
                padding: 8px 14px;
                border: 1.5px solid {BORDER};
                border-radius: 8px;
                font-size: 14px;
                background: {WHITE};
            }}
            QLineEdit#searchInput:focus {{
                border-color: {PRIMARY};
            }}
            QComboBox#sortCombo {{
                padding: 8px 12px;
                border: 1.5px solid {BORDER};
                border-radius: 8px;
                font-size: 13px;
                background: {WHITE};
            }}

            /* ===== STATUS & DETAIL ===== */
            QLabel#statusLabel {{
                color: {TEXT_LIGHT};
                font-size: 13px;
                padding: 4px 0;
            }}
            QFrame#detailFrame {{
                background: {WHITE};
                border: 1px solid {BORDER};
                border-radius: 10px;
                padding: 16px;
                margin-top: 8px;
            }}
            QLabel#detailName {{
                font-size: 18px;
                font-weight: bold;
                color: {TEXT_DARK};
            }}
            QLabel#detailInfo {{
                font-size: 13px;
                color: {TEXT_LIGHT};
                line-height: 1.6;
            }}
        """)


# ===========================
# ENTRY POINT
# ===========================

if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Font mặc định
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())