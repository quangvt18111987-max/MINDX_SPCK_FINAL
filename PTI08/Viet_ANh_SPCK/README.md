# Sneaker Vault 👟

Sneaker Vault là một ứng dụng Desktop mạnh mẽ được xây dựng bằng **Python (PyQt6)** nhằm giúp bạn quản lý bộ sưu tập giày Sneaker của mình. Ứng dụng cung cấp giao diện hiển thị hiện đại (phong cách Glassmorphism), biểu đồ trực quan và đầy đủ các tính năng Thêm, Sửa, Xóa (CRUD) sản phẩm.

---

## 🏗 Cấu Trúc Dự Án (Layered Architecture)

Dự án được tổ chức theo mô hình **MVC** (Model - View - Controller) phân tầng rõ ràng, giúp code dễ đọc, dễ bảo trì và mở rộng:

```text
📦 Viet ANh/
├── 📂 data/
│   ├── 📜 data_io.py          # (Tầng Data) Xử lý đọc/ghi trực tiếp vào file JSON
│   └── 🗄️ sneakers.json       # Cơ sở dữ liệu lưu thông tin các đôi giày
├── 📂 models/
│   └── 📜 models.py           # (Tầng Model) Chứa class SneakerItem và logic SneakerDatabase (CRUD)
├── 📂 ui/
│   ├── 📂 images/             # Thư mục lưu trữ hình ảnh của giày
│   └── 🎨 main_window.ui      # (Tầng View) File thiết kế giao diện tạo bởi Qt Designer
├── 📜 main.py                 # (Tầng Controller) Entry-point, xử lý tín hiệu giao diện và gọi Model
├── 🗄️ users.json              # File lưu trữ tài khoản người dùng
└── 📜 README.md               # Tài liệu dự án
```

---

## 🚀 Cách Hoạt Động Của Code

Để dễ dàng nắm bắt dự án, bạn nên theo dõi luồng xử lý theo các tầng sau:

### 1. Tầng Giao Diện (View)
- File `ui/main_window.ui` chứa toàn bộ thiết kế giao diện (nút bấm, bố cục, màu sắc).
- Bất kỳ thay đổi nào về thẩm mỹ đều được chỉnh sửa qua phần mềm **Qt Designer** rồi lưu vào file này. Giao diện được thiết kế dạng trang (StackedWidget).

### 2. Tầng Quản Lý Logic (Model & Data)
- **`data/data_io.py`**: Chỉ có một nhiệm vụ duy nhất là mở file `data/sneakers.json`, đọc ra list JSON, hoặc ghi mảng JSON đè lên file. Không chứa bất kỳ logic tính toán nào khác.
- **`models/models.py`**: 
  - `SneakerItem`: Định nghĩa cấu trúc của 1 đôi giày (mã, tên, giá, size...).
  - `SneakerDatabase`: Lưu trữ danh sách `SneakerItem` trong bộ nhớ, cung cấp các hàm quan trọng như `add_item`, `edit_item`, `delete_item` để tương tác với dữ liệu một cách an toàn, sau đó gọi `data_io` để tự động lưu xuống ổ cứng.

### 3. Tầng Điều Khiển (Controller)
- **`main.py`**: Đây là trái tim của ứng dụng.
  - Hàm `__init__`: Tải file `main_window.ui` lên và khởi tạo đối tượng `SneakerDatabase()`.
  - Các hàm **Connect Signals** (như `btn_add.clicked.connect(...)`): Lắng nghe thao tác click chuột của người dùng trên giao diện.
  - Các hàm **CRUD UI** (như `add_sneaker()`, `update_sneaker()`): Lấy dữ liệu từ các ô nhập liệu (TextBox), kiểm tra tính hợp lệ rồi gọi hàm tương ứng bên `SneakerDatabase` (Model) để xử lý. Sau khi Model báo thành công, Controller sẽ gọi hàm `refresh_table_data()` để vẽ lại giao diện.
  - Tính năng **Responsive**: Ở hàm `resizeEvent`, hệ thống sẽ lắng nghe thao tác kéo giãn cửa sổ để tự động tính toán lại số cột thẻ hiển thị.

---

## 🛠 Hướng Dẫn Thao Tác Cơ Bản

### Cài đặt thư viện
Bạn cần cài đặt các thư viện cần thiết trước khi chạy:
```bash
pip install PyQt6 matplotlib
```

### Chạy ứng dụng
Mở terminal tại thư mục gốc và chạy lệnh:
```bash
python main.py
```



---

*✨ Được thiết kế dành cho các Sneakerhead thực thụ!*
