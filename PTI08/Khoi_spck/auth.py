import sys
import os
import hashlib
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QMessageBox, QStackedWidget
from PyQt6.QtCore import Qt
from PyQt6 import uic

from data import data_io

# Đường dẫn tuyệt đối tới thư mục gốc dự án, tránh phụ thuộc CWD
CURRENT_DIR = os.path.dirname(os.path.realpath(__file__))


def hash_password(password):
    """Mã hoá mật khẩu bằng SHA-256 để tăng bảo mật khi lưu trữ"""
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


class AuthManager:
    """Quản lý toàn bộ luồng xác thực: Đăng nhập ↔ Đăng ký ↔ Trang chủ"""

    def __init__(self):
        # Tạo cửa sổ chính duy nhất chứa tất cả các màn hình
        self.window = QMainWindow()
        self.window.setWindowTitle("Quản Lý Kho Hải Sản")
        self.window.setMinimumSize(450, 550)

        # ── QStackedWidget giữ tất cả màn hình sống, tránh bị Qt xóa ──
        self.stack = QStackedWidget()
        self.window.setCentralWidget(self.stack)

        # ── Đường dẫn tuyệt đối tới các file dữ liệu ──
        self.accounts_path = os.path.join(CURRENT_DIR, "data", "accounts.json")

        # ── Khởi tạo màn hình Đăng Nhập ──
        self.login_widget = QWidget()
        uic.loadUi(os.path.join(CURRENT_DIR, "ui", "dang_nhap.ui"), self.login_widget)
        self.login_widget.btnLoginAction.clicked.connect(self.xu_ly_dang_nhap)
        self.login_widget.btnGoToRegister.clicked.connect(self.show_register)

        # Cho phép nhấn Enter để đăng nhập nhanh
        self.login_widget.inpPassword.returnPressed.connect(self.xu_ly_dang_nhap)

        # ── Khởi tạo màn hình Đăng Ký ──
        self.register_widget = QWidget()
        uic.loadUi(os.path.join(CURRENT_DIR, "ui", "dang_ky.ui"), self.register_widget)
        self.register_widget.btnRegisterAction.clicked.connect(self.xu_ly_dang_ky)
        self.register_widget.btnGoToLogin.clicked.connect(self.show_login)

        # Cho phép nhấn Enter để đăng ký nhanh
        self.register_widget.regConfirmPassword.returnPressed.connect(self.xu_ly_dang_ky)

        # ── Thêm các màn hình vào stack ──
        self.stack.addWidget(self.login_widget)     # index 0
        self.stack.addWidget(self.register_widget)  # index 1
        # MainWindow sẽ được thêm vào index 2 sau khi đăng nhập thành công

        # Biến giữ tham chiếu đến MainWindow (sẽ tạo sau khi đăng nhập thành công)
        self.main_window = None

        # Hiển thị màn hình đăng nhập đầu tiên
        self.show_login()
        self.window.show()

    # =====================================================================
    # CHUYỂN ĐỔI MÀN HÌNH
    # =====================================================================
    def show_login(self):
        """Hiển thị màn hình Đăng Nhập"""
        # Xóa MainWindow cũ khỏi stack nếu có
        if self.main_window:
            self.stack.removeWidget(self.main_window)
            self.main_window.deleteLater()
            self.main_window = None

        self.stack.setCurrentWidget(self.login_widget)
        self.window.setMinimumSize(450, 550)
        self.window.resize(450, 550)
        self.window.setWindowTitle("Đăng Nhập - Quản Lý Hải Sản")

        # Xóa sạch ô nhập liệu cũ
        self.login_widget.inpUsername.clear()
        self.login_widget.inpPassword.clear()

    def show_register(self):
        """Hiển thị màn hình Đăng Ký"""
        self.stack.setCurrentWidget(self.register_widget)
        self.window.setMinimumSize(450, 550)
        self.window.resize(450, 550)
        self.window.setWindowTitle("Đăng Ký - Quản Lý Hải Sản")

        # Xóa sạch ô nhập liệu cũ
        self.register_widget.regUsername.clear()
        self.register_widget.regPassword.clear()
        self.register_widget.regConfirmPassword.clear()

    def show_main(self):
        """Khởi tạo và hiển thị MainWindow sau khi đăng nhập thành công"""
        # Import ở đây để tránh circular import
        from main import MainWindow

        self.main_window = MainWindow(self)
        self.stack.addWidget(self.main_window)
        self.stack.setCurrentWidget(self.main_window)
        self.window.setMinimumSize(1100, 750)
        self.window.resize(1100, 750)
        self.window.setWindowTitle("Trang Chủ - Quản Lý Hải Sản")

    # =====================================================================
    # XỬ LÝ ĐĂNG NHẬP
    # =====================================================================
    def xu_ly_dang_nhap(self):
        """Kiểm tra tài khoản và mật khẩu (đã mã hoá SHA-256), cho phép vào MainWindow nếu hợp lệ"""
        username = self.login_widget.inpUsername.text().strip()
        password = self.login_widget.inpPassword.text().strip()

        # Validate đầu vào
        if not username or not password:
            QMessageBox.warning(
                self.window, "Lỗi đăng nhập",
                "Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu!"
            )
            return

        # Đọc dữ liệu tài khoản từ file JSON
        accounts = data_io.load_json_data(self.accounts_path)
        if not isinstance(accounts, dict):
            accounts = {}

        # Kiểm tra tài khoản tồn tại và mật khẩu khớp (so sánh hash SHA-256)
        if username in accounts:
            stored_password = accounts[username].get("password", "")
            hashed_input = hash_password(password)

            if stored_password == hashed_input:
                self.show_main()
                return

        QMessageBox.warning(
            self.window, "Đăng nhập thất bại",
            "Tên đăng nhập hoặc mật khẩu không chính xác!"
        )

    # =====================================================================
    # XỬ LÝ ĐĂNG KÝ
    # =====================================================================
    def xu_ly_dang_ky(self):
        """Tạo tài khoản mới với mật khẩu được mã hoá SHA-256 và lưu vào file JSON"""
        username = self.register_widget.regUsername.text().strip()
        password = self.register_widget.regPassword.text().strip()
        confirm = self.register_widget.regConfirmPassword.text().strip()

        # Validate đầu vào
        if not username or not password or not confirm:
            QMessageBox.warning(
                self.window, "Lỗi đăng ký",
                "Vui lòng nhập đầy đủ tất cả các trường thông tin!"
            )
            return

        if len(username) < 3:
            QMessageBox.warning(
                self.window, "Lỗi đăng ký",
                "Tên đăng nhập phải có ít nhất 3 ký tự!"
            )
            return

        if len(password) < 3:
            QMessageBox.warning(
                self.window, "Lỗi đăng ký",
                "Mật khẩu phải có ít nhất 3 ký tự!"
            )
            return

        if password != confirm:
            QMessageBox.warning(
                self.window, "Lỗi đăng ký",
                "Mật khẩu xác nhận không khớp! Vui lòng nhập lại."
            )
            return

        # Đọc dữ liệu tài khoản hiện có
        accounts = data_io.load_json_data(self.accounts_path)
        if not isinstance(accounts, dict):
            accounts = {}

        # Kiểm tra tên đăng nhập đã tồn tại chưa
        if username in accounts:
            QMessageBox.warning(
                self.window, "Lỗi đăng ký",
                f"Tên đăng nhập \"{username}\" đã được sử dụng! Vui lòng chọn tên khác."
            )
            return

        # Lưu tài khoản mới với mật khẩu đã được mã hoá SHA-256
        accounts[username] = {"password": hash_password(password)}
        data_io.write_json_data(accounts, self.accounts_path)

        QMessageBox.information(
            self.window, "Đăng ký thành công",
            f"Tài khoản \"{username}\" đã được tạo thành công!\nBạn có thể đăng nhập ngay bây giờ."
        )

        # Tự động chuyển sang màn hình đăng nhập
        self.show_login()
        self.login_widget.inpUsername.setText(username)  # Điền sẵn username vừa đăng ký


# =====================================================================
# ENTRY POINT — Khởi chạy ứng dụng
# =====================================================================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    auth = AuthManager()
    sys.exit(app.exec())
