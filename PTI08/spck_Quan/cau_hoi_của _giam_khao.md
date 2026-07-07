# 📋 BỘ CÂU HỎI PHỎNG VẤN DỰ ÁN
## Phần Mềm Quản Lý Võ Đường Vovinam — DOJO MASTER

> **Vai trò người hỏi:** Giám khảo cuộc thi lập trình ứng dụng
> **Tổng số câu hỏi:** 20
> **Phân loại:** Tổng quan → Kiến trúc → Chức năng → Kỹ thuật → Mở rộng

---

## 🟢 PHẦN 1: TỔNG QUAN DỰ ÁN (Câu 1–4)

### Câu 1: Ứng dụng của em giải quyết bài toán gì? Đối tượng sử dụng là ai?

> **Gợi ý trả lời:**
> Ứng dụng giải quyết bài toán **quản lý danh sách võ sinh** tại một võ đường Vovinam. Đối tượng sử dụng là **người quản lý võ đường** (võ sư, huấn luyện viên, thư ký). Ứng dụng cho phép thêm, sửa, xóa, xem thông tin võ sinh bao gồm: họ tên, ngày nhập học, cấp đai, số điện thoại và ảnh đại diện.

---

### Câu 2: Dự án sử dụng những công nghệ/thư viện nào? Tại sao em chọn chúng?

> **Gợi ý trả lời:**
> - **Python** — ngôn ngữ chính, dễ học, hỗ trợ OOP tốt.
> - **PyQt6** — framework GUI desktop mạnh mẽ, hỗ trợ thiết kế giao diện kéo thả bằng Qt Designer.
> - **JSON** — định dạng lưu trữ dữ liệu đơn giản, dễ đọc, không cần cài đặt cơ sở dữ liệu.
> - **Qt Designer** — công cụ thiết kế giao diện trực quan (tạo file `.ui`), giúp tách biệt giao diện và logic.

---

### Câu 3: Dự án có bao nhiêu file mã nguồn? Em có thể mô tả ngắn gọn vai trò của từng file?

> **Gợi ý trả lời:**
> Dự án có **3 file Python chính** và **5 file giao diện .ui**:
>
> | File | Vai trò |
> |------|---------|
> | `main.py` | Entry point — chứa 3 lớp cửa sổ: Đăng nhập, Đăng ký, Cửa sổ chính |
> | `models/models.py` | Tầng Model — định nghĩa class `VoSinh` (đối tượng) và `QuanLyVoSinh` (quản lý CRUD) |
> | `data/data_io.py` | Tầng Data — đọc/ghi dữ liệu JSON |
> | `widgets/dialog.py` | Tầng Widget — hộp thoại Thêm (`HopThoaiThem`) và Sửa (`HopThoaiSua`) |
> | `ui/*.ui` | Giao diện thiết kế bằng Qt Designer (login, register, main_window, add_dialog, edit_dialog) |

---

### Câu 4: Ứng dụng khi khởi động sẽ hiển thị màn hình nào đầu tiên? Luồng điều hướng chính của ứng dụng là gì?

> **Gợi ý trả lời:**
> Khi khởi động, ứng dụng hiển thị **màn hình Đăng nhập** (`CuaSoDangNhap`). Luồng điều hướng:
> 1. **Đăng nhập** → nhập username/password → nếu đúng → vào **Cửa sổ chính**
> 2. Từ Đăng nhập → bấm "Chưa có tài khoản?" → sang **Đăng ký** → đăng ký xong → quay lại Đăng nhập
> 3. Cửa sổ chính có **sidebar** với 3 nút: Trang Chủ, Quản Lý Võ Sinh, Thoát (đăng xuất)
> 4. Bấm "Thoát" → quay lại màn hình Đăng nhập

---

## 🔵 PHẦN 2: KIẾN TRÚC & THIẾT KẾ (Câu 5–9)

### Câu 5: Dự án áp dụng mô hình kiến trúc nào? Hãy mô tả các tầng.

> **Gợi ý trả lời:**
> Dự án áp dụng **mô hình phân tầng (Layered Architecture)** gồm 3 tầng:
> - **Tầng Data** (`data/data_io.py`): Chịu trách nhiệm đọc/ghi dữ liệu từ file JSON. Không biết gì về giao diện.
> - **Tầng Model** (`models/models.py`): Chứa logic nghiệp vụ — class đối tượng `VoSinh`, class quản lý `QuanLyVoSinh` với các thao tác CRUD. Gọi xuống tầng Data để lưu trữ.
> - **Tầng UI** (`main.py`, `widgets/dialog.py`, `ui/*.ui`): Giao diện người dùng, xử lý sự kiện, gọi tầng Model để thao tác dữ liệu.

---

### Câu 7: `QStackedWidget` là gì? Tại sao em dùng nó trong cửa sổ chính?

> **Gợi ý trả lời:**
> `QStackedWidget` là một widget cho phép **chồng nhiều trang (page) lên nhau**, mỗi lần chỉ hiển thị 1 trang. Em dùng nó trong cửa sổ chính để:
> - Tạo **2 trang**: `homePage` (Trang Chủ) và `CRUDPage` (Quản Lý Võ Sinh).
> - Khi bấm nút trên **sidebar**, gọi `setCurrentWidget()` để chuyển trang — giống kiểu chuyển tab nhưng mượt hơn.
> - Không cần mở nhiều cửa sổ riêng biệt, trải nghiệm giống ứng dụng một trang (SPA).

---

### Câu 8: Class `VoSinh` có phương thức `cap_nhat()` hoạt động như thế nào? Tại sao dùng `setattr()`?

> **Gợi ý trả lời:**
> Phương thức `cap_nhat()` nhận vào một dictionary `du_lieu_moi`, duyệt qua từng cặp (thuộc_tính, giá_trị):
> ```python
> def cap_nhat(self, du_lieu_moi: dict):
>     for thuoc_tinh, gia_tri in du_lieu_moi.items():
>         if gia_tri:
>             setattr(self, thuoc_tinh, gia_tri)
> ```
> - **`setattr(self, thuoc_tinh, gia_tri)`** cho phép gán giá trị cho thuộc tính **bằng tên (chuỗi)** một cách linh hoạt, thay vì phải viết `self.ten = ...`, `self.cap_dai = ...` cho từng trường.
> - Điều kiện `if gia_tri` đảm bảo chỉ cập nhật khi giá trị mới **không rỗng/None**, tránh ghi đè dữ liệu cũ bằng giá trị trống.

---

## 🟡 PHẦN 3: CHỨC NĂNG (Câu 10–15)

### Câu 10: Hệ thống đăng nhập/đăng ký hoạt động như thế nào? Dữ liệu tài khoản lưu ở đâu?

> **Gợi ý trả lời:**
> - Tài khoản lưu trong file `accounts.json` dưới dạng dict: `{"username": "password"}`.
> - **Đăng nhập**: Đọc file `accounts.json`, kiểm tra `username` có tồn tại và `password` có khớp không. Nếu đúng → mở cửa sổ chính; sai → hiện thông báo lỗi.
> - **Đăng ký**: Kiểm tra 3 điều kiện — (1) không để trống, (2) mật khẩu xác nhận phải khớp, (3) username chưa tồn tại. Nếu hợp lệ → thêm vào dict → ghi lại file JSON.

---

### Câu 11: Chức năng Thêm võ sinh hoạt động như thế nào từ lúc bấm nút đến khi dữ liệu được lưu?

> **Gợi ý trả lời:**
> Luồng chi tiết:
> 1. Bấm nút "Thêm Võ Sinh" → tạo `HopThoaiThem()` → hiển thị dialog (`exec()`)
> 2. Người dùng nhập: họ tên, chọn ngày, chọn cấp đai (ComboBox), nhập SĐT, chọn ảnh (tùy chọn)
> 3. Bấm OK → `lay_du_lieu_nhap()` thu thập dữ liệu thành **dict**
> 4. Kiểm tra tên không rỗng → gọi `self.db.them_vo_sinh(dict)`
> 5. Trong `them_vo_sinh()`: tự sinh `ma_so` mới = max(mã hiện tại) + 1, tạo object `VoSinh`, thêm vào list
> 6. Gọi `luu_vao_file()` → chuyển list object → list dict → ghi ra `data.json`
> 7. Quay lại giao diện → `lam_moi_danh_sach()` cập nhật QListWidget

---

### Câu 12: Khi sửa thông tin võ sinh, hộp thoại sửa khác gì so với hộp thoại thêm?

> **Gợi ý trả lời:**
> - **HopThoaiThem**: Các trường input **để trống**, ngày mặc định là ngày hiện tại (`QDate.currentDate()`).
> - **HopThoaiSua**: Nhận vào **đối tượng `VoSinh`** hiện tại, **điền sẵn (pre-fill)** tất cả dữ liệu cũ vào các trường: `nameInput.setText(vo_sinh.ten)`, `beltInput.setCurrentText(vo_sinh.cap_dai)`, v.v.
> - Về mặt code, cả hai có cùng phương thức `lay_du_lieu_nhap()` trả về dict, nhưng `HopThoaiSua` có thêm bước khởi tạo dữ liệu ban đầu trong `__init__`.

---

### Câu 13: Khi xóa võ sinh, ứng dụng có cơ chế xác nhận gì không? Mô tả luồng xóa.

> **Gợi ý trả lời:**
> Có, ứng dụng có **hộp thoại xác nhận** trước khi xóa:
> 1. Chọn võ sinh trong danh sách → Bấm nút "Xóa Võ Sinh"
> 2. Nếu chưa chọn → hiện cảnh báo "Vui lòng chọn một võ sinh để xóa."
> 3. Nếu đã chọn → hiện `QMessageBox.question()` với câu hỏi: "Bạn có chắc chắn muốn xóa võ sinh 'Tên'?"
> 4. Bấm **Yes** → gọi `self.db.xoa_vo_sinh(ten)` → tìm đối tượng theo tên → xóa khỏi list → lưu file JSON → làm mới danh sách
> 5. Bấm **No** → không làm gì

---

### Câu 14: Chức năng hiển thị chi tiết (ảnh + thông tin) khi chọn võ sinh hoạt động thế nào?

> **Gợi ý trả lời:**
> Khi người dùng **click chọn** một mục trong `memberList` (QListWidget), signal `itemSelectionChanged` kích hoạt hàm `hien_thi_chi_tiet()`:
> 1. Lấy tên võ sinh từ `data(100)` của item được chọn (role 100 = Qt.UserRole)
> 2. Tìm đối tượng `VoSinh` tương ứng từ database bằng `tim_vo_sinh_theo_ten()`
> 3. Hiển thị **tên + cấp đai** trên `infoLabel`
> 4. Nếu thuộc tính `anh` có giá trị và file ảnh tồn tại → load `QPixmap` → hiển thị trên `imageLabel`
> 5. Nếu không có ảnh → hiện text "Không có ảnh"

---

### Câu 15: Chức năng chọn ảnh đại diện cho võ sinh hoạt động như thế nào?

> **Gợi ý trả lời:**
> Khi bấm nút "Chọn Ảnh" (`uploadImgButton`):
> 1. Mở hộp thoại `QFileDialog.getOpenFileName()` để người dùng chọn file ảnh (hỗ trợ `.png`, `.jpg`, `.jpeg`)
> 2. Nếu chọn được file → dùng `QDir.current().relativeFilePath(ten_file)` để chuyển đường dẫn tuyệt đối thành **đường dẫn tương đối** (so với thư mục gốc dự án)
> 3. Hiển thị đường dẫn tương đối trên `imageInput` (QLineEdit đặt `readOnly = true` để người dùng không sửa tay)
> 4. Đường dẫn tương đối này được lưu vào file JSON (ví dụ: `"ui/images/avatar_1.png"`)



## 🟣 PHẦN 5: ĐÁNH GIÁ & MỞ RỘNG (Câu 19–20)

### Câu 19: Nếu có thêm thời gian, em sẽ cải thiện hoặc bổ sung chức năng gì cho ứng dụng?

> **Gợi ý trả lời:**
> Có thể đề cập một số ý sau:
> 1. **Tìm kiếm/lọc** võ sinh theo tên, cấp đai.
> 2. **Sắp xếp** danh sách theo tên, ngày nhập học, cấp đai.
> 3. **Mã hóa mật khẩu** bằng `bcrypt` hoặc `hashlib`.
> 4. **Chuyển sang SQLite** để quản lý dữ liệu tốt hơn.
> 5. **Thống kê**: biểu đồ số lượng võ sinh theo cấp đai, theo năm nhập học.
> 6. **Xuất/nhập dữ liệu** (export CSV, PDF).
> 7. **Phân quyền** người dùng (admin/viewer).
> 8. **Validate** dữ liệu đầu vào chặt chẽ hơn (số điện thoại đúng format, tên không trùng, v.v.).

---

### Câu 20: Dự án có hạn chế gì mà em nhận thấy? Em sẽ khắc phục chúng như thế nào?

> **Gợi ý trả lời:**
> Một số hạn chế và cách khắc phục:
>
> | Hạn chế | Cách khắc phục |
> |---------|---------------|
> | Mật khẩu lưu plain text | Dùng `hashlib.sha256()` hoặc `bcrypt` để hash |
> | Tìm kiếm võ sinh theo **tên** (`tim_vo_sinh_theo_ten`) — nếu 2 người trùng tên sẽ chỉ trả về người đầu tiên | Tìm theo `ma_so` (ID duy nhất) thay vì tên |
> | Không có validation SĐT | Dùng regex kiểm tra format số điện thoại |
> | Ghi toàn bộ file JSON mỗi lần sửa/xóa | Chuyển sang SQLite để UPDATE/DELETE từng record |
> | Ảnh lưu bằng đường dẫn tương đối — nếu di chuyển thư mục dự án sẽ mất ảnh | Copy ảnh vào thư mục `ui/images/` khi upload, lưu đường dẫn nội bộ |
> | Chưa có chức năng tìm kiếm, sắp xếp | Thêm QSearchBar + sort buttons trên trang CRUD |

---

> [!TIP]
> **Mẹo khi trả lời phỏng vấn:**
> - Trả lời rõ ràng, có cấu trúc (nêu vấn đề → giải thích → ví dụ minh họa).
> - Thừa nhận hạn chế một cách trung thực, kèm theo **hướng khắc phục** — giám khảo đánh giá cao sự tự nhận biết.
> - Khi bị hỏi kỹ thuật, có thể chỉ ra **dòng code cụ thể** trong file nào để chứng minh mình hiểu dự án.
> - Chuẩn bị sẵn **demo** chạy ứng dụng thực tế để minh họa cho câu trả lời.
