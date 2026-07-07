from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, 
                             QDialog, QFileDialog)
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
from PyQt6.uic import loadUi

class StoryCardWidget(QWidget):
    """Thẻ truyện hiển thị trên trang chủ"""
    def __init__(self, story, parent=None):
        super().__init__(parent)
        self.story = story
        
        layout = QVBoxLayout(self)
        self.setStyleSheet("background-color: #313244; border-radius: 10px; padding: 10px;")
        
        # Ảnh bìa
        self.lbl_image = QLabel(self)
        pixmap = QPixmap(story.anh_bia)
        if pixmap.isNull():
            self.lbl_image.setText("No Image")
            self.lbl_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        else:
            self.lbl_image.setPixmap(pixmap.scaled(150, 200, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            self.lbl_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.lbl_image)
        
        # Tiêu đề
        self.lbl_title = QLabel(story.ten_truyen)
        self.lbl_title.setStyleSheet("font-weight: bold; font-size: 14px; color: #89b4fa;")
        self.lbl_title.setWordWrap(True)
        self.lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.lbl_title)


class StoryDialog(QDialog):
    """Hộp thoại Thêm/Sửa truyện. Giao diện được nạp từ file UI tương ứng."""
    def __init__(self, parent=None, story=None):
        super().__init__(parent)
        
        # Phân biệt Thêm mới hay Sửa để nạp giao diện phù hợp
        if story is None:
            loadUi("ui/add_dialog.ui", self)
        else:
            loadUi("ui/edit_dialog.ui", self)
            
            # Nếu là sửa, điền sẵn thông tin cũ vào ô
            self.inpTitle.setText(story.ten_truyen)
            self.inpAuthor.setText(story.tac_gia)
            self.inpDesc.setText(story.tom_tat)
            self.inpImage.setText(story.anh_bia)
            
        # Kết nối các nút bấm
        self.btnBrowse.clicked.connect(self.browse_image)
        self.btnSave.clicked.connect(self.accept)    # Accept sẽ đóng dialog và trả về True
        self.btnCancel.clicked.connect(self.reject)  # Reject sẽ đóng dialog và trả về False

    # MỞ CỬA SỔ CHỌN FILE ẢNH
    def browse_image(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Chọn ảnh bìa", "", "Images (*.png *.jpg *.jpeg)")
        if file_path:
            self.inpImage.setText(file_path)

    # TRẢ VỀ DỮ LIỆU ĐÃ NHẬP TRONG CÁC Ô
    def get_data(self):
        return (
            self.inpTitle.text().strip(),
            self.inpAuthor.text().strip(),
            self.inpDesc.toPlainText().strip(),
            self.inpImage.text().strip()
        )
