# 📂 Cấu Trúc Dự Án PyQt6 - CRUD Application

## Tổng Quan

Đây là một ứng dụng desktop được xây dựng bằng **Python** + **PyQt6**, áp dụng mô hình phân tầng (layered architecture) với các chức năng:
- **CRUD** (Create, Read, Update, Delete) dữ liệu
- **Giao diện đồ họa** (GUI) thiết kế bằng Qt Designer (`.ui` files)
- **Text-to-Speech (TTS)** cho các nút bấm
- **Lưu trữ dữ liệu** bằng file JSON

---

## Cây Thư Mục

```
project_root/
├── main.py                      # Entry point - Cửa sổ chính
├── data/                        # Tầng Data (Dữ liệu)
│   ├── data.json                # File lưu trữ dữ liệu JSON
│   └── data_io.py               # Module đọc/ghi dữ liệu JSON
├── models/                      # Tầng Model (Nghiệp vụ)
│   └── models.py                # Định nghĩa class đối tượng + Database
├── widgets/                     # Tầng Widget (Các thành phần UI tùy chỉnh)
│   └── dialog.py                # Các hộp thoại (Add/Edit Dialog)
└── ui/                          # Tầng UI (Giao diện)
    ├── main_window1.ui          # File giao diện chính (Qt Designer)
    ├── add_dialog.ui            # File giao diện hộp thoại thêm mới
    ├── edit_dialog.ui           # File giao diện hộp thoại chỉnh sửa
    ├── images/                  # Thư mục chứa ảnh nội dung
    │   ├── frieren.jpg
    │   ├── hunterxhunter.jpg
    │   ├── jujutsu-kaisen.jpg
    │   ├── mononoke-hime.jpg
    │   └── one-piece.jpg
```

---

## Mô Tả Chi Tiết Từng Tầng

### 1. `main.py` — Entry Point (Điểm khởi đầu)

**Vai trò**: Khởi tạo ứng dụng, tạo cửa sổ chính, kết nối các thành phần lại với nhau.

**Cấu trúc class `MainWindow(QMainWindow)`**:

```python
class MainWindow(QMainWindow):
    # Hằng số đường dẫn đến file .ui
    UI_LOCATION = os.path.join("ui/main_window1.ui")

    def __init__(self, parent: QApplication):
        # 1. Load file giao diện .ui bằng uic.loadUi()
        # 2. Thiết lập trang mặc định cho StackedWidget
        # 3. Khởi tạo Database (models) và load dữ liệu
        # 5. Setup trang CRUD (hiển thị danh sách, kết nối sự kiện)
        # 6. Khởi tạo engine TTS (pyttsx3)
        # 7. Hiển thị cửa sổ (self.show())

    def setup_CRUD_page(self):
        # Hiển thị danh sách item lên QListWidget
        # Kết nối sự kiện click cho tất cả QPushButton (TTS)
        # Kết nối nút Add, Edit, Delete

    # Phương thức điều hướng trang (on_XXXButton_toggled/clicked)
    # Phương thức CRUD: add(), edit(), delete()
    # Phương thức TTS: speak_text()
```

**Nguyên tắc thiết kế**:
- Dùng `uic.loadUi()` để load giao diện từ file `.ui` (KHÔNG compile sang `.py`)
- Thiết kế UI (màu sắc, widget) được cài đặt trực tiếp trong file UI hoặc hardcode bằng code, không dùng file QSS bên ngoài.
- Sử dụng `QStackedWidget` để chuyển đổi giữa các trang
- Tên phương thức theo quy ước `on_<objectName>_<signal>` để auto-connect

---

### 2. `data/` — Tầng Data (Đọc/Ghi dữ liệu)

#### `data/data_io.py`

**Vai trò**: Module chứa các hàm đọc (READ) và ghi (WRITE) dữ liệu từ/vào file JSON.

```python
def load_json_data() -> list[dict]:
    """Đọc dữ liệu từ file JSON, trả về list of dict"""
    with open("data/data.json", "r") as json_in:
        json_data = json.load(json_in)
    return json_data

def write_json_data(json_data: list[dict]):
    """Ghi dữ liệu (list of dict) vào file JSON"""
    with open("data/data.json", "w") as json_out:
        json.dump(json_data, json_out)
```

#### `data/data.json`

**Vai trò**: File lưu trữ dữ liệu dạng JSON array.

**Cấu trúc dữ liệu**:
```json
[
  {
    "id": 0,
    "title": "Tên item",
    "release_date": "Jul 1997",
    "image": "ui/images/ten-anh.jpg",
    "rating": 0,
    "link": "https://..."
  }
]
```

**Quy tắc**:
- `id`: Số nguyên tự tăng
- `release_date`: Format `"%b %Y"` (ví dụ: "Jul 1997", "Sep 2023")
- `image`: Đường dẫn tương đối đến file ảnh
- `rating`: Số thực (float), mặc định = 0
- `link`: URL hoặc `"None"`

---

### 3. `models/` — Tầng Model (Lớp nghiệp vụ)

#### `models/models.py`

**Vai trò**: Chứa các class đại diện cho đối tượng dữ liệu và database (quản lý danh sách đối tượng).

**Class `AnimeItem` (Đối tượng dữ liệu)**:
```python
class AnimeItem:
    def __init__(self, anime_id, title, release_date, image=None, rating=None, link=None):
        self.id = anime_id
        self.title = title
        self.release_date = release_date
        self.image = image
        self.rating = float(rating) if rating else 0
        self.link = link

    def update(self, new_data: dict):
        """Cập nhật thuộc tính từ dict, chỉ cập nhật khi giá trị mới có nội dung"""
        for attribute, value in new_data.items():
            if value:
                setattr(self, attribute, value)
```

**Class `AnimeDatabase` (Quản lý dữ liệu)**:
```python
class AnimeDatabase:
    def __init__(self):
        self.anime_item_list = list()           # Danh sách đối tượng
        self.anime_dict_data = data_io.load_json_data()  # Dữ liệu thô (dict)

    # --- Chuyển đổi dữ liệu ---
    def load_data(self):         # dict -> đối tượng (khi khởi tạo)
    def items_to_data(self):     # đối tượng -> dict (khi lưu)

    # --- CRUD ---
    def add_item(self, anime_dict)      # Thêm mới
    def edit_item(self, title, new_dict) # Sửa theo title
    def delete_item(self, title)         # Xóa theo title
    def get_first_item_by_title(self, title)  # Tìm 1 item theo title

    # --- Tìm kiếm & Sắp xếp ---
    def search_by_title(self, search_title) -> list[AnimeItem]
    def sort_item_by_rating(self, top=None)
    def sort_item_by_title(self, top=None)
    def sort_item_by_date(self, top=None)

    # --- Tiện ích ---
    def get_title_list(self) -> list[str]  # Lấy danh sách title
```

**Nguyên tắc**:
- Database giữ **2 bản sao**: danh sách đối tượng (`anime_item_list`) và dữ liệu thô (`anime_dict_data`)
- Mỗi thao tác thay đổi dữ liệu → chuyển đổi lại → gọi `data_io.write_json_data()` để lưu ngay
- Sắp xếp dùng `operator.attrgetter()` hoặc lambda

---

### 4. `widgets/` — Tầng Widget (Thành phần UI tùy chỉnh)

#### `widgets/dialog.py`

**Vai trò**: Chứa các class hộp thoại (Dialog) tùy chỉnh cho chức năng Add và Edit.

**Class `AddDialog(QDialog)`**:
```python
class AddDialog(QDialog):
    UI_LOCATION = os.path.join(UI_DIR, "add_dialog.ui")

    def __init__(self):
        # Load .ui
        # Kết nối nút upload ảnh → browse_files()
        # Setup format ngày tháng cho QDateEdit

    def browse_files(self) -> str:
        """Mở QFileDialog để chọn ảnh"""

    def return_input_fields(self) -> dict:
        """Thu thập tất cả trường input và trả về dict"""
        return {
            "title": ...,
            "release_date": ...,   # Format "%b %Y"
            "image": ...,          # Đường dẫn tương đối
            "rating": ...,         # float hoặc None
            "link": ...            # URL hoặc "None"
        }
```

**Class `EditDialog(QDialog)`**:
```python
class EditDialog(QDialog):
    # Tương tự AddDialog nhưng:
    # - Nhận vào đối tượng AnimeItem để hiển thị dữ liệu hiện tại
    # - Pre-fill tất cả các trường với dữ liệu hiện tại
```

**Nguyên tắc**:
- Mỗi dialog load `.ui` riêng
- Dùng `QDir.relativeFilePath()` để lưu đường dẫn ảnh tương đối
- Phương thức `return_input_fields()` trả về dict chuẩn hóa để tầng Model xử lý

---

### 5. `ui/` — Tầng UI (Tài nguyên giao diện)

#### File `.ui` (Qt Designer)

| File | Mô tả |
|------|--------|
| `main_window1.ui` | Giao diện cửa sổ chính với sidebar + StackedWidget (3 trang: Home, Ranking, CRUD) |
| `add_dialog.ui` | Giao diện hộp thoại thêm mới (các trường: title, release_date, image, rating, link) |
| `edit_dialog.ui` | Giao diện hộp thoại chỉnh sửa (tương tự add_dialog) |

**Quy tắc đặt tên widget trong .ui**:
- Sidebar buttons: `homeButton`, `rankButton`, `CRUDButton`, `exitButton`
- CRUD buttons: `addButton`, `editButton`, `removeButton`
- List widget: `animeList`
- Stacked widget: `stackedWidget`
- Input fields: `titleInput`, `releasedateInput`, `uploadImgButton`, `ratingInput`, `urlInput`
- Button box: `buttonBox`

#### Thư mục `images/`
- Chứa ảnh nội dung (poster), định dạng `.jpg`
- Đường dẫn tham chiếu trong data: `"ui/images/ten-anh.jpg"`

---

## Luồng Hoạt Động (Flow)

### Khởi động ứng dụng
```
main.py
  └── QApplication → MainWindow.__init__()
        ├── uic.loadUi("ui/main_window1.ui")     # Load giao diện
        ├── AnimeDatabase()                        # Khởi tạo DB
        │     └── data_io.load_json_data()         # Đọc JSON
        ├── AnimeDatabase.load_data()              # Dict → Đối tượng
        ├── setup_CRUD_page()                      # Hiển thị danh sách
        ├── pyttsx3.init()                         # Khởi tạo TTS
        └── self.show()                            # Hiển thị cửa sổ
```

### Thêm mới (Add)
```
Nhấn nút "Add"
  └── Tạo AddDialog → dialog.exec()
        ├── [OK] → return_input_fields() → dict
        │     ├── QListWidget.insertItem()         # Cập nhật UI
        │     └── AnimeDatabase.add_item(dict)     # Lưu vào DB
        │           └── data_io.write_json_data()  # Ghi JSON
        └── [Cancel] → Không làm gì
```

### Chỉnh sửa (Edit)
```
Chọn item → Nhấn nút "Edit"
  └── Lấy đối tượng AnimeItem từ DB
      └── Tạo EditDialog(item) → dialog.exec()
            ├── [OK] → return_input_fields() → dict
            │     ├── QListWidget item.setText()       # Cập nhật UI
            │     └── AnimeDatabase.edit_item(title, dict) # Cập nhật DB
            │           └── data_io.write_json_data()  # Ghi JSON
            └── [Cancel] → Không làm gì
```

### Xóa (Delete)
```
Chọn item → Nhấn nút "Delete"
  └── QMessageBox.question() → Xác nhận
        ├── [Yes] → QListWidget.takeItem()             # Xóa khỏi UI
        │     └── AnimeDatabase.delete_item(title)     # Xóa khỏi DB
        │           └── data_io.write_json_data()      # Ghi JSON
        └── [No] → Không làm gì
```

---

## Thư Viện Sử Dụng

| Thư viện | Phiên bản | Mục đích |
|----------|-----------|----------|
| `PyQt6` | — | Framework GUI |
| `speech_recognition` | — | Nhận dạng giọng nói (import nhưng chưa sử dụng) |
| `pyttsx3` | — | Text-to-Speech cho các nút bấm |

---

## Bảng Màu (Color Palette)

| Mã màu | Sử dụng |
|--------|---------|
| `#f26419` | Màu chủ đạo (cam) — Header, gradient, text accent |
| `#ffd1b8` | Màu highlight nhạt — Button checked state |
| `#fff` | Màu trắng — Background sidebar, text, button |
| `#000` | Màu đen — Gradient stop, text |

---

## Hướng Dẫn Tạo Dự Án Tương Tự

### Bước 1: Tạo cấu trúc thư mục
```
my_project/
├── main.py
├── data/
│   ├── data.json
│   └── data_io.py
├── models/
│   └── models.py
├── widgets/
│   └── dialog.py
└── ui/
    ├── main_window.ui
    ├── add_dialog.ui
    ├── edit_dialog.ui
    └── images/
```

### Bước 2: Thiết kế giao diện
1. Dùng **Qt Designer** tạo file `.ui` cho cửa sổ chính và các dialog
2. Đặt tên `objectName` cho tất cả widget theo quy ước nhất quán
3. Sử dụng `QStackedWidget` để tạo nhiều trang trong cùng 1 cửa sổ
4. Tạo sidebar bằng `QToolButton` với chế độ `checkable` và `autoExclusive`

### Bước 3: Viết tầng Data (`data/`)
1. Tạo file JSON với cấu trúc array of objects
2. Viết 2 hàm cơ bản: `load_json_data()` và `write_json_data()`

### Bước 4: Viết tầng Model (`models/`)
1. Tạo class đại diện cho **một đối tượng** (Item) với phương thức `update()`
2. Tạo class **Database** quản lý danh sách đối tượng
3. Implement đầy đủ CRUD + search + sort
4. Mỗi thao tác thay đổi → tự động ghi file JSON

### Bước 5: Viết tầng Widget (`widgets/`)
1. Tạo class Dialog kế thừa `QDialog`
2. Load `.ui` trong `__init__`
3. Viết phương thức `return_input_fields()` trả về dict chuẩn hóa

### Bước 6: Viết `main.py`
1. Tạo class MainWindow kế thừa `QMainWindow`
2. Load UI, khởi tạo database
3. Kết nối sự kiện (signal/slot)
4. Implement các phương thức CRUD gọi đến dialog + database

### Bước 8: Chạy ứng dụng
```python
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow(app)
    sys.exit(app.exec())
```

---

## Lưu Ý Quan Trọng

> [!IMPORTANT]
> - Tất cả đường dẫn file đều dùng **đường dẫn tương đối** từ thư mục gốc dự án
> - Phải chạy ứng dụng từ **thư mục gốc dự án** (nơi chứa `main.py`)
> - File `.ui` được load **trực tiếp** bằng `uic.loadUi()`, KHÔNG cần compile sang `.py`
> - Dùng StyleSheet trực tiếp trong Qt Designer hoặc setStyleSheet trong code (không dùng file rời)
> - Database ghi file JSON **ngay sau mỗi thao tác thay đổi** (không có batch save)
> - Tên phương thức `on_<objectName>_<signal>` sẽ được PyQt6 **tự động kết nối** với widget tương ứng (auto-connect)
