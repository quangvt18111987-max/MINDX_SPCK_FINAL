import sys, json, datetime, os
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QMessageBox, QStackedWidget
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.uic import loadUi
from models.model import StoryDatabase
from widgets.dialog import StoryCardWidget, StoryDialog

# ============================================================
#   HÀM XỬ LÝ TÀI KHOẢN (đọc/ghi file accounts.json)
# ============================================================

# ĐỌC DANH SÁCH TÀI KHOẢN TỪ FILE JSON
def get_accounts():
    if not os.path.exists("data/accounts.json"):
        return {}
    with open("data/accounts.json", "r", encoding="utf-8") as f:
        noi_dung = f.read().strip()
        return json.loads(noi_dung) if noi_dung else {}

# GHI DANH SÁCH TÀI KHOẢN VÀO FILE JSON
def save_accounts(data):
    with open("data/accounts.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

# LẤY SỐ TRUYỆN ĐÃ ĐỌC CỦA NGƯỜI DÙNG
def get_read_count(username):
    return get_accounts().get(username, {}).get("read_count", 0)

# TĂNG SỐ TRUYỆN ĐÃ ĐỌC LÊN 1
def update_read_count(username):
    accs = get_accounts()
    if username in accs:
        accs[username]["read_count"] = accs[username].get("read_count", 0) + 1
        save_accounts(accs)

# ============================================================
#   MÀN HÌNH ĐĂNG NHẬP / ĐĂNG KÝ
# ============================================================

class AuthManager(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("E-Reader Authentication")
        self.resize(400, 400)

        # Tạo StackedWidget để chuyển giữa trang Đăng nhập và Đăng ký
        self.stack = QStackedWidget(self)
        self.setCentralWidget(self.stack)

        # Load giao diện từ file .ui
        self.login_w = QWidget()
        self.reg_w = QWidget()
        loadUi("ui/dang_nhap.ui", self.login_w)
        loadUi("ui/dang_ky.ui", self.reg_w)

        self.stack.addWidget(self.login_w)
        self.stack.addWidget(self.reg_w)

        # Kết nối nút bấm
        self.login_w.btnLoginAction.clicked.connect(self.login)
        self.login_w.btnGoToRegister.clicked.connect(lambda: self.stack.setCurrentWidget(self.reg_w))
        self.reg_w.btnRegisterAction.clicked.connect(self.register)
        self.reg_w.btnGoToLogin.clicked.connect(lambda: self.stack.setCurrentWidget(self.login_w))

    # XỬ LÝ ĐĂNG NHẬP
    def login(self):
        usr = self.login_w.inpUsername.text().strip()
        pwd = self.login_w.inpPassword.text().strip()
        accs = get_accounts()

        if usr in accs and accs[usr].get("password") == pwd:
            QMessageBox.information(self, "Thành công", "Đăng nhập thành công!")
            self.main_win = MainWindow(self, usr)
            self.main_win.show()
            self.close()
        else:
            QMessageBox.warning(self, "Lỗi", "Sai thông tin hoặc để trống!")

    # XỬ LÝ ĐĂNG KÝ TÀI KHOẢN MỚI
    def register(self):
        usr = self.reg_w.regUsername.text().strip()
        pwd = self.reg_w.regPassword.text().strip()

        if pwd != self.reg_w.regConfirmPassword.text().strip():
            QMessageBox.warning(self, "Lỗi", "Mật khẩu không khớp!")
            return

        accs = get_accounts()
        if usr in accs:
            QMessageBox.warning(self, "Lỗi", "Tài khoản tồn tại!")
            return

        accs[usr] = {"password": pwd, "read_count": 0}
        save_accounts(accs)
        QMessageBox.information(self, "Thành công", "Đăng ký thành công!")
        self.stack.setCurrentWidget(self.login_w)
        self.login_w.inpUsername.setText(usr)

# ============================================================
#   THẺ TRUYỆN (hiển thị trên lưới Trang Chủ)
# ============================================================

class ClickableCard(StoryCardWidget):
    """Thẻ truyện có thể click và double-click"""
    def __init__(self, story, parent_win, parent=None):
        super().__init__(story, parent)
        self.parent_win = parent_win

    # CLICK 1 LẦN = CHỌN TRUYỆN
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.parent_win.select_story(self)

    # CLICK 2 LẦN = MỞ ĐỌC TRUYỆN
    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if hasattr(self.parent_win, 'show_story_detail'):
                self.parent_win.show_story_detail(self.story)
            else:
                self.parent_win.read_story(self.story)

    # ĐỔI VIỀN KHI ĐƯỢC CHỌN
    def set_selected(self, selected):
        if selected:
            self.setStyleSheet("background-color: #45475a; border: 2px solid #89b4fa; border-radius: 10px; padding: 8px;")
        else:
            self.setStyleSheet("background-color: #313244; border: none; border-radius: 10px; padding: 10px;")

# ============================================================
#   MÀN HÌNH CHÍNH (Trang Chủ, Đọc Truyện, Cài Đặt, Giới Thiệu)
# ============================================================

class MainWindow(QMainWindow):
    def __init__(self, auth_manager, username="Guest"):
        super().__init__()
        self.auth_manager = auth_manager
        self.username = username
        self.selected_card = None

        # Cỡ chữ và màu mặc định
        self.current_font_size = 14
        self.current_accent_color = "#e7514c"

        # Load giao diện và dữ liệu
        loadUi("ui/trang_chu.ui", self)
        self.base_stylesheet = self.styleSheet()
        self.db = StoryDatabase()

        # Hiển thị số truyện đã đọc
        self.lblStats.setText(f"📖 Truyện đã đọc: {get_read_count(self.username)}")

        # Kết nối các nút điều hướng
        self.btnNavLogout.clicked.connect(self.logout)
        self.btnNavHome.clicked.connect(lambda: self.stackedWidget.setCurrentWidget(self.pageHome))
        self.btnNavSettings.clicked.connect(lambda: self.stackedWidget.setCurrentWidget(self.pageSettings))
        self.btnNavAbout.clicked.connect(lambda: self.stackedWidget.setCurrentWidget(self.pageAbout))

        # Kết nối các nút chức năng
        self.btnSaveSettings.clicked.connect(self.apply_dynamic_settings)
        self.btnAddProduct.clicked.connect(self.add_story)
        self.btnEditProduct.clicked.connect(self.edit_story)
        self.btnDeleteProduct.clicked.connect(self.delete_story)
        self.btnBackToHome.clicked.connect(lambda: self.stackedWidget.setCurrentWidget(self.pageHome))
        
        if hasattr(self, 'btnBackFromDetail'):
            self.btnBackFromDetail.clicked.connect(lambda: self.stackedWidget.setCurrentWidget(self.pageHome))
            self.btnReadStory.clicked.connect(lambda: self.read_story(self.current_story))

        # Khởi tạo trang chủ và load cài đặt đã lưu
        self.load_stories_to_grid()
        self.stackedWidget.setCurrentWidget(self.pageHome)
        self.load_settings()

    # ---- LOAD/SAVE CÀI ĐẶT ----

    # ĐỌC CÀI ĐẶT ĐÃ LƯU TỪ FILE SETTINGS.JSON
    def load_settings(self):
        if not os.path.exists("data/settings.json"):
            return
        with open("data/settings.json", "r", encoding="utf-8") as f:
            noi_dung = f.read().strip()
            if noi_dung:
                settings = json.loads(noi_dung)
                self.combo_font_size.setCurrentText(settings.get("font_size_text", ""))
                self.combo_theme.setCurrentText(settings.get("theme", ""))
                self.combo_font_color.setCurrentText(settings.get("accent_color_text", ""))
                self.apply_dynamic_settings(show_popup=False)

    # ---- ĐIỀU HƯỚNG ----

    # ĐĂNG XUẤT, QUAY VỀ MÀN HÌNH ĐĂNG NHẬP
    def logout(self):
        self.auth_manager.show()
        self.close()

    # ---- QUẢN LÝ TRUYỆN (CRUD) ----

    # CHỌN MỘT THẺ TRUYỆN TRÊN LƯỚI
    def select_story(self, card):
        if self.selected_card:
            self.selected_card.set_selected(False)
        self.selected_card = card
        self.selected_card.set_selected(True)

    # TẢI DANH SÁCH TRUYỆN LÊN LƯỚI HIỂN THỊ
    def load_stories_to_grid(self):
        self.selected_card = None
        layout = self.scrollAreaWidgetContents.layout()
        if layout:
            while layout.count():
                item = layout.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()

        row, col = 0, 0
        for story in self.db.sp_list:
            layout.addWidget(ClickableCard(story, self), row, col)
            col += 1
            if col > 3:
                col = 0
                row += 1

    # THÊM TRUYỆN MỚI
    def add_story(self):
        dialog = StoryDialog(self)
        if dialog.exec():
            title, author, desc, img = dialog.get_data()
            if not title:
                QMessageBox.warning(self, "Lỗi", "Vui lòng nhập tên truyện!")
                return
            self.db.add_item(title, author, desc, img)
            self.log_history(f"Thêm truyện mới: {title}")
            self.load_stories_to_grid()

    # SỬA TRUYỆN ĐÃ CHỌN
    def edit_story(self):
        if not self.selected_card:
            QMessageBox.warning(self, "Lỗi", "Chọn truyện để sửa!")
            return
        dialog = StoryDialog(self, story=self.selected_card.story)
        if dialog.exec():
            title, author, desc, img = dialog.get_data()
            if not title:
                QMessageBox.warning(self, "Lỗi", "Vui lòng nhập tên truyện!")
                return
            self.db.edit_item(self.selected_card.story.ma_truyen, title, author, desc, img)
            self.log_history(f"Sửa truyện: {title}")
            self.load_stories_to_grid()

    # XÓA TRUYỆN ĐÃ CHỌN
    def delete_story(self):
        if not self.selected_card:
            QMessageBox.warning(self, "Lỗi", "Chọn truyện để xóa!")
            return
        ten = self.selected_card.story.ten_truyen
        confirm = QMessageBox.question(
            self, "Xác nhận", f'Xóa truyện "{ten}"?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if confirm == QMessageBox.StandardButton.Yes:
            self.db.delete_item(self.selected_card.story.ma_truyen)
            self.log_history(f"Xóa truyện: {ten}")
            self.load_stories_to_grid()

    # ---- ĐỌC TRUYỆN ----
    
    # MỞ TRANG CHI TIẾT TRUYỆN
    def show_story_detail(self, story):
        self.current_story = story
        self.lblDetailTitle.setText(story.ten_truyen)
        self.lblDetailAuthor.setText(f"Tác giả: {story.tac_gia}")
        self.lblDetailDesc.setHtml(f"<p style='font-size: {self.current_font_size}px;'>{story.tom_tat}</p>")
        
        pixmap = QPixmap(story.anh_bia)
        if not pixmap.isNull():
            self.lblDetailImage.setPixmap(pixmap.scaled(300, 420, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        else:
            self.lblDetailImage.setText("No Image")
            
        self.stackedWidget.setCurrentWidget(self.pageStoryDetail)

    # MỞ TRANG ĐỌC TRUYỆN
    def read_story(self, story, log=True):
        self.current_story = story
        self.lblReadTitle.setText(story.ten_truyen)
        sz = self.current_font_size
        tc = self.current_accent_color

        # Tạo nội dung HTML cho trang đọc
        html = f"""
        <div style="padding: 10px;">
            <p align="center" style="font-size: {sz}px; font-style: italic; color: #888;">
                Tác giả: {story.tac_gia}
            </p>
            <hr style="width: 50%; color: #888;">
            <p style="margin: 15px 20px; font-size: {sz}px; text-align: justify;">
                <b>Tóm tắt:</b> {story.tom_tat}
            </p>
        """
        # Thêm từng chương
        for title, text in story.chapters.items():
            html += f"""
            <h2 style="margin-top: 30px; color: {tc};">{title}</h2>
            <p style="font-size: {sz}px; line-height: 1.8; text-align: justify;">
                {text.replace(chr(92) + 'n', '<br>')}
            </p>
            """
        html += "</div>"
        self.txtContent.setHtml(html)
        self.stackedWidget.setCurrentWidget(self.pageReading)

        # Ghi lịch sử đọc
        if log:
            self.log_history(f"Đọc truyện: {story.ten_truyen}")
            update_read_count(self.username)
            self.lblStats.setText(f"📖 Truyện đã đọc: {get_read_count(self.username)}")

    # ---- GHI LỊCH SỬ ----

    # GHI HÀNH ĐỘNG VÀO FILE HISTORY.JSON
    def log_history(self, action):
        data = []
        if os.path.exists("data/history.json"):
            with open("data/history.json", "r", encoding="utf-8") as f:
                noi_dung = f.read().strip()
                if noi_dung:
                    data = json.loads(noi_dung)

        thoi_gian = datetime.datetime.now().strftime("%d/%m %H:%M")
        data.append(f"📌 [{thoi_gian}] {action}")
        with open("data/history.json", "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    # ---- CÀI ĐẶT GIAO DIỆN ----

    # ÁP DỤNG CÀI ĐẶT GIAO DIỆN (THEME, CỠ CHỮ, MÀU SẮC)
    def apply_dynamic_settings(self, show_popup=True):

        # --- 1. Lấy cỡ chữ từ combobox ---
        sz_text = self.combo_font_size.currentText()
        # Trích số từ chuỗi như "Lớn (22px)" → 22
        so = ""
        for ky_tu in sz_text:
            if ky_tu.isdigit():
                so += ky_tu
        sz = int(so) if so else 14

        # --- 2. Lấy theme và màu điểm nhấn ---
        thm = self.combo_theme.currentText()
        col = self.combo_font_color.currentText()

        # Màu mặc định: Giao diện Sáng
        bg_main = "#fafafa"      # Nền chính
        bg_control = "#ffffff"   # Nền ô nhập liệu
        bg_sidebar = "#f2d5a9"   # Nền thanh bên
        text_color = "#333333"   # Màu chữ

        if "Tối" in thm or "Dark" in thm:
            bg_main, bg_control, bg_sidebar, text_color = "#1e1e2e", "#313244", "#11111b", "#cdd6f4"
        elif "Sepia" in thm:
            bg_main, bg_control, bg_sidebar, text_color = "#f4ecd8", "#eadeca", "#dfd5be", "#433422"

        # Màu điểm nhấn
        if "Xanh" in col:
            accent = "#8397b3"
        elif "Vàng" in col:
            accent = "#ebcd54"
        else:
            accent = "#e7514c"

        # Lưu vào biến để dùng ở các hàm khác
        self.current_font_size = sz
        self.current_accent_color = accent

        # --- 3. Tính chiều rộng sidebar theo cỡ chữ ---
        sidebar_w = int(230 * sz / 14)

        # --- 4. Tạo CSS động ---
        qss = f"""
        QWidget, QLabel, QPushButton, QLineEdit, QTextEdit, QComboBox {{
            font-size: {sz}px;
        }}
        QMainWindow, QWidget#centralwidget, QWidget#pageHome,
        QWidget#pageReading, QWidget#pageSettings, QWidget#pageAbout, QDialog, QWidget#pageStoryDetail {{
            background-color: {bg_main}; color: {text_color};
        }}
        QLabel#lblDetailTitle {{
            color: {accent}; font-size: {sz + 16}px; font-weight: bold;
        }}
        QLabel#lblDetailAuthor {{
            color: #888; font-size: {sz + 2}px; font-style: italic;
        }}
        QPushButton#btnReadStory {{
            background-color: {accent}; color: white; border-radius: 12px;
            font-size: {sz + 4}px; font-weight: bold; padding: 15px 30px;
        }}
        QPushButton#btnBackFromDetail {{
            background-color: {bg_control}; color: {text_color}; border-radius: 10px;
            font-size: {sz}px; padding: 10px 20px; border: 1px solid #45475a;
        }}
        QPushButton#btnReadStory:hover {{ opacity: 0.8; }}
        QPushButton#btnBackFromDetail:hover {{ background-color: #45475a; }}
        
        QDialog QLabel#lblHeader {{
            color: {accent}; font-size: {sz + 8}px; font-weight: bold;
        }}
        QDialog QLineEdit, QDialog QTextEdit {{
            background-color: {bg_control}; color: {text_color};
            border: 2px solid #8397b3; border-radius: 10px; padding: 8px;
        }}
        QDialog QLineEdit:focus, QDialog QTextEdit:focus {{
            border: 2px solid {accent};
        }}
        QDialog QPushButton {{
            border-radius: 10px; font-weight: bold; padding: 10px;
        }}
        QDialog QPushButton#btnBrowse {{
            background-color: #8397b3; color: white;
        }}
        QDialog QPushButton#btnSave {{
            background-color: {accent}; color: white; min-height: {sz + 15}px;
        }}
        QDialog QPushButton#btnCancel {{
            background-color: #dddddd; color: #333333; min-height: {sz + 15}px;
        }}
        QFrame#sidebar {{
            background-color: {bg_sidebar};
            min-width: {sidebar_w}px; max-width: {sidebar_w}px;
        }}
        QScrollArea QWidget {{ background-color: transparent; }}
        QLineEdit, QTextEdit, QComboBox {{
            background-color: {bg_control}; color: {text_color};
            border: 1px solid #45475a;
        }}
        QComboBox QAbstractItemView {{
            background-color: {bg_control}; color: {text_color};
            selection-background-color: {accent}; selection-color: white;
            outline: none;
        }}
        QComboBox QAbstractItemView::item {{
            color: {text_color}; padding: 8px; font-size: {sz}px;
        }}
        QComboBox QAbstractItemView::item:selected {{
            background-color: {accent}; color: white;
        }}
        QLabel {{ color: {text_color}; }}
        QLabel#label_home_title, QLabel#labelSettings,
        QLabel#labelAboutTitle, QLabel#lblReadTitle, QLabel#label_logo {{
            color: {accent}; font-size: {sz + 12}px; font-weight: bold;
        }}
        QLabel#labelTheme, QLabel#labelFontSize, QLabel#labelFontColor {{
            color: {accent}; font-weight: bold; min-height: {sz + 10}px;
        }}
        QPushButton#btnAddProduct, QPushButton#btnSaveSettings {{
            background-color: {accent}; color: white;
            border: none; border-radius: 12px;
            font-size: {sz}px; padding: 10px; min-height: {sz + 15}px;
        }}
        QPushButton#btnEditProduct, QPushButton#btnDeleteProduct, QLabel#lblStats, QPushButton#btnBackToHome {{
            min-height: {sz + 15}px; padding: 5px 15px;
        }}
        QPushButton#btnBackToHome {{
            max-width: {sz * 10}px;
        }}
        QFrame#sidebar QPushButton {{
            color: {accent}; font-size: {sz + 2}px; font-weight: bold;
        }}
        QFrame#sidebar QPushButton:hover, QFrame#sidebar QPushButton:checked {{
            background-color: {accent}; color: white;
        }}
        QPushButton#btnNavLogout {{
            color: {accent}; font-size: {sz + 2}px; font-weight: bold;
        }}
        QPushButton#btnNavLogout:hover {{
            background-color: {accent}; color: white;
        }}
        """

        # --- 5. Áp dụng CSS ---
        full_qss = self.base_stylesheet + "\n" + qss
        self.setStyleSheet(full_qss)

        # --- 6. Cập nhật trang Giới Thiệu ---
        about_html = f"""
        <h2 style="color:{accent};">Comic Haven E-Reader v4.0</h2>
        <p>Ứng dụng đọc và quản lý truyện tranh với phong cách Modern Comic.</p>
        <br/>
        <p><b>Công nghệ sử dụng:</b></p>
        <ul>
            <li><b>Ngôn ngữ:</b> Python 3</li>
            <li><b>Giao diện:</b> PyQt6 &amp; Qt Designer</li>
            <li><b>Dữ liệu:</b> JSON</li>
            <li><b>Styling:</b> QSS (Qt Style Sheets)</li>
        </ul>
        <br/>
        <p><b>Tính năng nổi bật:</b></p>
        <ul>
            <li>Giao diện UI/UX đồng bộ màu sắc</li>
            <li>Quản lý truyện (Thêm, Sửa, Xóa)</li>
            <li>Chế độ đọc truyện toàn màn hình</li>
            <li>Tùy chỉnh linh hoạt (Cỡ chữ, Màu sắc, Theme)</li>
        </ul>
        <br/>
        <p style="color:{accent};">© 2026 Comic Haven Studio.</p>
        """
        self.txtAbout.setHtml(about_html)

        # --- 7. Lưu cài đặt ---
        settings = {"font_size_text": sz_text, "theme": thm, "accent_color_text": col}
        with open("data/settings.json", "w", encoding="utf-8") as f:
            json.dump(settings, f, ensure_ascii=False)

        # --- 8. Cập nhật trang đọc nếu đang đọc ---
        if self.stackedWidget.currentWidget() == self.pageReading:
            if hasattr(self, "current_story"):
                self.read_story(self.current_story, log=False)

        if show_popup:
            QMessageBox.information(self, "Thành Công", "Đã áp dụng cài đặt!")

# ============================================================
#   KHỞI CHẠY ỨNG DỤNG
# ============================================================

if __name__ == "__main__":
    app = QApplication(sys.argv)
    manager = AuthManager()
    manager.show()
    sys.exit(app.exec())