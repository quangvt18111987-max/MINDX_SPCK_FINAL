import os
import sys
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QLineEdit, QSpinBox, QDoubleSpinBox,
    QDateEdit, QTextEdit, QPushButton, QDialogButtonBox,
    QFileDialog, QComboBox, QMessageBox
)
from PyQt6.QtCore import QDate, QDir, Qt
from PyQt6.QtGui import QPixmap


# Danh sách nhóm điều trị phổ biến
NHOM_DIEU_TRI = [
    "Giảm đau, hạ sốt",
    "Kháng sinh",
    "Vitamin & khoáng chất",
    "Tiêu hóa, dạ dày",
    "Dị ứng, miễn dịch",
    "Tim mạch, huyết áp",
    "Tiểu đường",
    "Chống viêm",
    "Tiêu chảy",
    "Hô hấp",
    "Thần kinh",
    "Da liễu",
    "Mắt",
    "Khác"
]


class AddDialog(QDialog):
    """Hộp thoại thêm thuốc mới"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Thêm thuốc mới")
        self.setMinimumWidth(450)
        self.image_path = ""
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # Form layout
        form = QFormLayout()
        form.setSpacing(10)

        # Tên thuốc
        self.titleInput = QLineEdit()
        self.titleInput.setPlaceholderText("Ví dụ: Paracetamol 500mg")
        form.addRow("Tên thuốc *:", self.titleInput)

        # Nhóm điều trị
        self.groupInput = QComboBox()
        self.groupInput.addItems(NHOM_DIEU_TRI)
        self.groupInput.setEditable(True)
        form.addRow("Nhóm điều trị *:", self.groupInput)

        # Hạn sử dụng
        self.expiryInput = QDateEdit()
        self.expiryInput.setCalendarPopup(True)
        self.expiryInput.setDate(QDate.currentDate().addYears(2))
        self.expiryInput.setDisplayFormat("dd/MM/yyyy")
        form.addRow("Hạn sử dụng *:", self.expiryInput)

        # Đơn giá
        self.priceInput = QDoubleSpinBox()
        self.priceInput.setRange(0, 99999999)
        self.priceInput.setSuffix(" VNĐ")
        self.priceInput.setDecimals(0)
        self.priceInput.setSingleStep(1000)
        form.addRow("Đơn giá:", self.priceInput)

        # Kho còn
        self.stockInput = QSpinBox()
        self.stockInput.setRange(0, 999999)
        self.stockInput.setSuffix(" hộp/vỉ")
        form.addRow("Số lượng tồn kho:", self.stockInput)

        # Mô tả
        self.descInput = QTextEdit()
        self.descInput.setMaximumHeight(80)
        self.descInput.setPlaceholderText("Mô tả ngắn về thuốc...")
        form.addRow("Mô tả:", self.descInput)

        # Ảnh
        img_layout = QHBoxLayout()
        self.imgLabel = QLabel("Chưa chọn ảnh")
        self.imgLabel.setStyleSheet("color: #999; font-style: italic;")
        self.uploadImgButton = QPushButton("📁 Chọn ảnh...")
        self.uploadImgButton.clicked.connect(self.browse_files)
        img_layout.addWidget(self.imgLabel, 1)
        img_layout.addWidget(self.uploadImgButton)
        form.addRow("Hình ảnh:", img_layout)

        # Preview ảnh
        self.imgPreview = QLabel()
        self.imgPreview.setFixedHeight(100)
        self.imgPreview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.imgPreview.hide()
        form.addRow("", self.imgPreview)

        layout.addLayout(form)

        # Button Box
        self.buttonBox = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self.buttonBox.accepted.connect(self.validate_and_accept)
        self.buttonBox.rejected.connect(self.reject)
        layout.addWidget(self.buttonBox)

        # Style
        self.setStyleSheet("""
            QDialog {
                background-color: #f8f9fa;
                font-family: 'Segoe UI', Arial;
                font-size: 13px;
            }
            QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit, QTextEdit {
                padding: 6px 10px;
                border: 1px solid #ddd;
                border-radius: 6px;
                background: white;
                font-size: 13px;
            }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus,
            QDoubleSpinBox:focus, QDateEdit:focus, QTextEdit:focus {
                border-color: #0d9488;
            }
            QPushButton {
                padding: 6px 16px;
                border-radius: 6px;
                font-size: 13px;
            }
        """)

    def browse_files(self):
        """Mở QFileDialog để chọn ảnh"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Chọn ảnh thuốc", "",
            "Images (*.png *.jpg *.jpeg *.bmp *.gif)"
        )
        if file_path:
            # Lưu đường dẫn tương đối
            project_dir = QDir(os.getcwd())
            self.image_path = project_dir.relativeFilePath(file_path)
            self.imgLabel.setText(os.path.basename(file_path))
            self.imgLabel.setStyleSheet("color: #0d9488; font-style: normal; font-weight: bold;")

            # Preview
            pixmap = QPixmap(file_path)
            if not pixmap.isNull():
                self.imgPreview.setPixmap(
                    pixmap.scaledToHeight(100, Qt.TransformationMode.SmoothTransformation)
                )
                self.imgPreview.show()

    def validate_and_accept(self):
        """Kiểm tra dữ liệu trước khi chấp nhận"""
        if not self.titleInput.text().strip():
            QMessageBox.warning(self, "Thiếu thông tin", "Vui lòng nhập tên thuốc!")
            self.titleInput.setFocus()
            return
        self.accept()

    def return_input_fields(self) -> dict:
        """Thu thập tất cả trường input và trả về dict"""
        return {
            "tenthuoc": self.titleInput.text().strip(),
            "nhomdieutri": self.groupInput.currentText(),
            "hansudung": self.expiryInput.date().toString("dd/MM/yyyy"),
            "dongia": self.priceInput.value(),
            "khocon": self.stockInput.value(),
            "image": self.image_path if self.image_path else None,
            "mota": self.descInput.toPlainText().strip()
        }


class EditDialog(QDialog):
    """Hộp thoại chỉnh sửa thuốc - Pre-fill dữ liệu hiện tại"""

    def __init__(self, medicine_item, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Sửa thuốc: {medicine_item.tenthuoc}")
        self.setMinimumWidth(450)
        self.medicine_item = medicine_item
        self.image_path = medicine_item.image or ""
        self.setup_ui()
        self.prefill_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        form = QFormLayout()
        form.setSpacing(10)

        # Tên thuốc
        self.titleInput = QLineEdit()
        form.addRow("Tên thuốc *:", self.titleInput)

        # Nhóm điều trị
        self.groupInput = QComboBox()
        self.groupInput.addItems(NHOM_DIEU_TRI)
        self.groupInput.setEditable(True)
        form.addRow("Nhóm điều trị *:", self.groupInput)

        # Hạn sử dụng
        self.expiryInput = QDateEdit()
        self.expiryInput.setCalendarPopup(True)
        self.expiryInput.setDisplayFormat("dd/MM/yyyy")
        form.addRow("Hạn sử dụng *:", self.expiryInput)

        # Đơn giá
        self.priceInput = QDoubleSpinBox()
        self.priceInput.setRange(0, 99999999)
        self.priceInput.setSuffix(" VNĐ")
        self.priceInput.setDecimals(0)
        self.priceInput.setSingleStep(1000)
        form.addRow("Đơn giá:", self.priceInput)

        # Kho còn
        self.stockInput = QSpinBox()
        self.stockInput.setRange(0, 999999)
        self.stockInput.setSuffix(" hộp/vỉ")
        form.addRow("Số lượng tồn kho:", self.stockInput)

        # Mô tả
        self.descInput = QTextEdit()
        self.descInput.setMaximumHeight(80)
        form.addRow("Mô tả:", self.descInput)

        # Ảnh
        img_layout = QHBoxLayout()
        self.imgLabel = QLabel("Chưa chọn ảnh")
        self.imgLabel.setStyleSheet("color: #999; font-style: italic;")
        self.uploadImgButton = QPushButton("📁 Chọn ảnh...")
        self.uploadImgButton.clicked.connect(self.browse_files)
        img_layout.addWidget(self.imgLabel, 1)
        img_layout.addWidget(self.uploadImgButton)
        form.addRow("Hình ảnh:", img_layout)

        # Preview ảnh
        self.imgPreview = QLabel()
        self.imgPreview.setFixedHeight(100)
        self.imgPreview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.imgPreview.hide()
        form.addRow("", self.imgPreview)

        layout.addLayout(form)

        # Button Box
        self.buttonBox = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self.buttonBox.accepted.connect(self.validate_and_accept)
        self.buttonBox.rejected.connect(self.reject)
        layout.addWidget(self.buttonBox)

        # Style
        self.setStyleSheet("""
            QDialog {
                background-color: #f8f9fa;
                font-family: 'Segoe UI', Arial;
                font-size: 13px;
            }
            QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit, QTextEdit {
                padding: 6px 10px;
                border: 1px solid #ddd;
                border-radius: 6px;
                background: white;
                font-size: 13px;
            }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus,
            QDoubleSpinBox:focus, QDateEdit:focus, QTextEdit:focus {
                border-color: #0d9488;
            }
            QPushButton {
                padding: 6px 16px;
                border-radius: 6px;
                font-size: 13px;
            }
        """)

    def prefill_data(self):
        """Điền dữ liệu hiện tại vào các trường"""
        item = self.medicine_item

        self.titleInput.setText(item.tenthuoc)

        # Set nhóm điều trị
        index = self.groupInput.findText(item.nhomdieutri)
        if index >= 0:
            self.groupInput.setCurrentIndex(index)
        else:
            self.groupInput.setEditText(item.nhomdieutri)

        # Set hạn sử dụng
        try:
            from datetime import datetime
            date = datetime.strptime(item.hansudung, "%d/%m/%Y")
            self.expiryInput.setDate(QDate(date.year, date.month, date.day))
        except (ValueError, AttributeError):
            self.expiryInput.setDate(QDate.currentDate())

        self.priceInput.setValue(float(item.dongia))
        self.stockInput.setValue(int(item.khocon))
        self.descInput.setPlainText(item.mota or "")

        # Set ảnh
        if item.image:
            self.image_path = item.image
            self.imgLabel.setText(os.path.basename(item.image))
            self.imgLabel.setStyleSheet("color: #0d9488; font-style: normal; font-weight: bold;")

            if os.path.exists(item.image):
                pixmap = QPixmap(item.image)
                if not pixmap.isNull():
                    self.imgPreview.setPixmap(
                        pixmap.scaledToHeight(100, Qt.TransformationMode.SmoothTransformation)
                    )
                    self.imgPreview.show()

    def browse_files(self):
        """Mở QFileDialog để chọn ảnh"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Chọn ảnh thuốc", "",
            "Images (*.png *.jpg *.jpeg *.bmp *.gif)"
        )
        if file_path:
            project_dir = QDir(os.getcwd())
            self.image_path = project_dir.relativeFilePath(file_path)
            self.imgLabel.setText(os.path.basename(file_path))
            self.imgLabel.setStyleSheet("color: #0d9488; font-style: normal; font-weight: bold;")

            pixmap = QPixmap(file_path)
            if not pixmap.isNull():
                self.imgPreview.setPixmap(
                    pixmap.scaledToHeight(100, Qt.TransformationMode.SmoothTransformation)
                )
                self.imgPreview.show()

    def validate_and_accept(self):
        """Kiểm tra dữ liệu trước khi chấp nhận"""
        if not self.titleInput.text().strip():
            QMessageBox.warning(self, "Thiếu thông tin", "Vui lòng nhập tên thuốc!")
            self.titleInput.setFocus()
            return
        self.accept()

    def return_input_fields(self) -> dict:
        """Thu thập tất cả trường input và trả về dict"""
        return {
            "tenthuoc": self.titleInput.text().strip(),
            "nhomdieutri": self.groupInput.currentText(),
            "hansudung": self.expiryInput.date().toString("dd/MM/yyyy"),
            "dongia": self.priceInput.value(),
            "khocon": self.stockInput.value(),
            "image": self.image_path if self.image_path else None,
            "mota": self.descInput.toPlainText().strip()
        }
