# 🎤 Bộ Câu Hỏi Giám Khảo - Cuộc Thi Lập Trình
## Dự án: **E-Reader Application (PyQt6)**

# PHẦN 1: CÂU HỎI VỀ CHỨC NĂNG (20 câu)

### Câu 1: Ứng dụng của em giải quyết vấn đề gì? Đối tượng người dùng là ai?
> **Gợi ý:** Ứng dụng E-Reader giải quyết nhu cầu đọc và quản lý truyện tranh trên máy tính. Đối tượng là học sinh, sinh viên hoặc bất kỳ ai yêu thích truyện tranh. Thay vì phải mở trình duyệt web và xem quảng cáo, người dùng có thể đọc offline ngay trên Desktop với giao diện đẹp mắt và có thể tùy chỉnh theo sở thích cá nhân.

### Câu 2: Ứng dụng có mấy chức năng chính? Em hãy liệt kê.
> **Gợi ý:** Có 5 chức năng chính:
> 1. **Đăng nhập / Đăng ký** tài khoản.
> 2. **Quản lý truyện (CRUD)**: Thêm, Sửa, Xóa truyện.
> 3. **Xem chi tiết truyện**: Trang giới thiệu truyện (ảnh bìa, tóm tắt, tác giả).
> 4. **Đọc truyện**: Hiển thị nội dung các chương bằng HTML.
> 5. **Cài đặt giao diện**: Thay đổi Theme, Cỡ chữ, Màu điểm nhấn.
> 
> Ngoài ra còn có: Ghi lịch sử hoạt động, Đếm số truyện đã đọc, Trang Giới thiệu.


### Câu 3: Khi người dùng mở ứng dụng lần đầu tiên, họ sẽ thấy gì? Quy trình để vào được trang chủ như thế nào?
> **Gợi ý:** Người dùng sẽ thấy **màn hình Đăng nhập** (`dang_nhap.ui`). Nếu chưa có tài khoản, bấm nút "Đăng ký" để chuyển sang form đăng ký (`dang_ky.ui`). Sau khi đăng ký xong, hệ thống tự quay về form đăng nhập và điền sẵn tên tài khoản vừa tạo. Khi đăng nhập thành công, cửa sổ đăng nhập sẽ đóng lại (`self.close()`) và cửa sổ chính `MainWindow` sẽ hiện ra với Trang chủ hiển thị lưới truyện.

---

### Câu 4: Điều gì xảy ra nếu người dùng nhập sai mật khẩu khi đăng nhập?
> **Gợi ý:** Hệ thống sẽ hiện hộp thoại cảnh báo (`QMessageBox.warning`) với thông báo *"Sai thông tin hoặc để trống!"*. Người dùng không thể vào Trang chủ cho đến khi nhập đúng. Kiểm tra mật khẩu nằm ở dòng 72 main.py: `if usr in accs and accs[usr].get("password") == pwd`.

---

### Câu 5: Nếu người dùng đăng ký tài khoản mà tên đã tồn tại thì sao?
> **Gợi ý:** Hệ thống kiểm tra trùng lặp ở dòng 89-92 trong `main.py`. Nếu `usr in accs` là `True`, sẽ hiện cảnh báo *"Tài khoản tồn tại!"* và `return` ngay lập tức, không cho phép tạo tài khoản trùng.

---

### Câu 6: Trên Trang chủ, người dùng tương tác với các thẻ truyện bằng cách nào?
> **Gợi ý:** Có 2 cách tương tác:
> - **Click 1 lần (Single Click):** Chọn thẻ truyện, viền sẽ sáng lên bằng màu xanh để đánh dấu. Sau đó có thể bấm nút Sửa hoặc Xóa.
> - **Nhấp đúp (Double Click):** Mở Trang Chi Tiết Truyện với ảnh bìa lớn, tóm tắt, tác giả và nút "Đọc Truyện".

---

### Câu 7: Quy trình thêm một truyện mới vào thư viện diễn ra như thế nào?
> **Gợi ý:** Bấm nút "Thêm Truyện" → Hộp thoại `add_dialog.ui` hiện ra → Nhập tên truyện (bắt buộc), tác giả, tóm tắt, đường dẫn ảnh bìa (có thể bấm "Tải ảnh lên" để chọn file) → Bấm "Thêm Truyện" → Hệ thống tự sinh mã truyện (ví dụ `T0013`), lưu vào `truyen.json`, ghi lịch sử, và làm mới lưới hiển thị.

---

### Câu 8: Khi sửa truyện, làm sao hệ thống biết cần sửa truyện nào?
> **Gợi ý:** Người dùng phải **click 1 lần** vào thẻ truyện trước để chọn (biến `self.selected_card` sẽ lưu thẻ đó). Khi bấm nút "Sửa Truyện", hệ thống kiểm tra `self.selected_card`. Nếu chưa chọn thì hiện cảnh báo. Nếu đã chọn, hệ thống mở hộp thoại `edit_dialog.ui` và truyền đối tượng `story` vào để **điền sẵn** thông tin cũ vào các ô nhập liệu. phần này code  ở dòng 386 main.py

---

### Câu 9: Khi xóa truyện, có bước xác nhận nào không? Tại sao cần?
> **Gợi ý:** Có. Hệ thống hiện hộp thoại xác nhận (`QMessageBox.question`) hỏi: *"Xóa truyện [tên truyện]?"* với 2 nút Yes/No. Chỉ khi bấm Yes mới thực sự xóa. Lý do: Tránh người dùng vô tình xóa nhầm → đây là **nguyên tắc UX** rất quan trọng (Confirmation before destructive action).

---

### Câu 10: Trang Chi Tiết Truyện hiển thị những thông tin gì? Và người dùng có thể làm gì ở trang này?
> **Gợi ý:** Trang hiển thị: **ảnh bìa lớn** (300x420px), **tên truyện** (font to, màu điểm nhấn), **tác giả** (chữ nghiêng, màu xám), và **tóm tắt nội dung**. Người dùng có 2 hành động: Bấm **"📖 Đọc Truyện"** để vào trang đọc, hoặc bấm **"Trở về"** để quay lại Trang chủ.

---

### Câu 11: Nội dung truyện (các chương) được hiển thị bằng công nghệ gì?
> **Gợi ý:** Bằng **HTML/CSS nội tuyến (inline)** được render bởi widget `QTextBrowser` (tên gọi trong code là `txtContent`). Mỗi chương được tạo bằng thẻ `<h2>` cho tiêu đề và `<p>` cho nội dung, có căn lề 2 bên (`text-align: justify`) và khoảng cách dòng `line-height: 1.8` để dễ đọc.

---

### Câu 12: Hệ thống đếm "Số truyện đã đọc" hoạt động như thế nào?
> **Gợi ý:** Mỗi khi người dùng mở đọc một truyện (hàm `read_story` với `log=True`), hệ thống gọi hàm `update_read_count(username)` để tăng giá trị `read_count` trong `accounts.json` lên 1. Con số này được hiển thị trên Trang chủ bằng label `lblStats`: *"📖 Truyện đã đọc: X"*.

---

### Câu 13: Cài đặt giao diện hỗ trợ những tùy chọn nào?
> **Gợi ý:** 3 tùy chọn:
> 1. **Cỡ chữ**: Nhỏ (12px), Vừa (18px), Lớn (22px), Rất lớn (28px).
> 2. **Chủ đề (Theme)**: Sáng (Modern Comic), Tối (Dark Cyberpunk), Giấy Cổ (Sepia).
> 3. **Màu điểm nhấn (Accent Color)**: Đỏ Coral, Xanh Slate, Vàng Năng Động.

---

### Câu 14: Khi thay đổi cài đặt, những phần nào của ứng dụng bị ảnh hưởng?
> **Gợi ý:** **Toàn bộ ứng dụng** đều bị ảnh hưởng, bao gồm:
> - Trang chủ, Trang đọc, Trang cài đặt, Trang giới thiệu.
> - **Trang chi tiết truyện** (pageStoryDetail).
> - Thậm chí cả **Hộp thoại** Thêm/Sửa truyện (QDialog) cũng đổi theo.
> - Thanh sidebar cũng tự động co giãn theo cỡ chữ.
> - Nếu đang ở trang đọc truyện, nội dung cũng được render lại ngay lập tức.

---

### Câu 15: Cài đặt có được lưu lại khi tắt ứng dụng không?
> **Gợi ý:** Có. Mỗi khi bấm "Lưu cài đặt", hệ thống ghi 3 thông số vào file `data/settings.json`. Khi mở lại ứng dụng, hàm `load_settings()` sẽ đọc file này và áp dụng lại đúng cài đặt cũ mà không cần người dùng chọn lại.

---

### Câu 16: Lịch sử hoạt động của người dùng được ghi lại ở đâu? Ghi những gì?
> **Gợi ý:** Được ghi vào file `data/history.json`. Mỗi mục ghi có dạng: `"📌 [06/07 11:30] Đọc truyện: Naruto"`. Hệ thống ghi lại 3 loại hành động: **Thêm truyện mới**, **Sửa truyện**, **Xóa truyện** và **Đọc truyện**. Mỗi mục kèm theo ngày/giờ chính xác từ `datetime.now()`.

---

### Câu 17: Chức năng Đăng xuất hoạt động như thế nào?
> **Gợi ý:** Khi bấm nút "Đăng xuất" trên sidebar, hàm `logout()` được gọi. Nó thực hiện 2 việc: (1) Hiện lại cửa sổ Đăng nhập (`self.auth_manager.show()`) và (2) Đóng cửa sổ chính (`self.close()`). Người dùng quay về màn hình đăng nhập và có thể đăng nhập bằng tài khoản khác.

---

### Câu 18: Nếu file `truyen.json` bị xóa hoặc trống, ứng dụng có bị lỗi không?
> **Gợi ý:** Không bị lỗi. Trong `model.py` dòng 35, hàm `load_data()` kiểm tra `os.path.exists(self.filepath)`. Nếu file không tồn tại, biến `raw_data` vẫn giữ giá trị `[]` (danh sách rỗng), và ứng dụng sẽ khởi động bình thường với Trang chủ trống, không có thẻ truyện nào.

---

### Câu 19: Ứng dụng hỗ trợ bao nhiêu truyện? Có giới hạn không?
> **Gợi ý:** Hiện tại ứng dụng tích hợp sẵn **12 bộ truyện** nổi tiếng (Naruto, One Piece, Doraemon, Dragon Ball, Attack on Titan, v.v.) với ảnh bìa chất lượng cao. Về lý thuyết, **không có giới hạn** số lượng truyện vì dữ liệu lưu trong file JSON và lưới hiển thị dùng `QGridLayout` với `QScrollArea`, có thể cuộn vô hạn.

---

### Câu 20: Ứng dụng có thể chạy trên những hệ điều hành nào?
> **Gợi ý:** Vì sử dụng Python và PyQt6 (framework đa nền tảng), ứng dụng có thể chạy trên **Windows, macOS và Linux** mà không cần thay đổi mã nguồn. Chỉ cần cài Python và thư viện PyQt6 bằng lệnh `pip install PyQt6`.

---

# PHẦN 2: CÂU HỎI VỀ CODE, THIẾT KẾ & LẬP TRÌNH (20 câu)

---

### Câu 21: Em sử dụng mô hình kiến trúc (Architecture Pattern) nào cho dự án? Hãy giải thích.
> **Gợi ý:** Dự án áp dụng mô hình **tách biệt theo chức năng (modular)**, gần giống **MVC** (Model-View-Controller):
> - **Model** (`models/model.py`): Quản lý dữ liệu truyện (`StoryItem`, `StoryDatabase`) và thao tác đọc/ghi JSON.
> - **View** (thư mục `ui/`): Các file `.ui` thiết kế bằng Qt Designer, chỉ chứa giao diện thuần túy, không có logic.
> - **Controller** (`main.py`): Chứa toàn bộ logic xử lý sự kiện, điều hướng, và kết nối Model với View.

---

### Câu 22: Tại sao em dùng `QStackedWidget` thay vì mở nhiều cửa sổ riêng?
> **Gợi ý:** `QStackedWidget` cho phép **chồng nhiều trang** (page) lên cùng một vị trí và chỉ hiển thị 1 trang tại một thời điểm. Ưu điểm:
> - Chuyển trang **nhanh chóng** không cần tạo/hủy cửa sổ → tốn ít tài nguyên.
> - Giao diện liền mạch, mượt mà hơn, giống ứng dụng di động hiện đại.
> - Dữ liệu trên các trang được giữ nguyên khi chuyển qua lại.
> 
> Hiện tại ứng dụng có 5 trang: `pageHome` trang chủ, `pageStoryDetail` trang chi tiết truyện, `pageReading` trang đọc truyện, `pageSettings` trang cài đặt, `pageAbout` trang giới thiệu.

---

### Câu 23: Giải thích cách hoạt động của class `ClickableCard`. Tại sao em kế thừa từ `StoryCardWidget`?
> **Gợi ý:** `StoryCardWidget` (trong `dialog.py`) là thẻ truyện **cơ bản** chỉ biết hiển thị ảnh + tên. `ClickableCard` (trong `main.py`) **kế thừa** (`inheritance`) từ nó và bổ sung thêm:
> - `mousePressEvent`: Xử lý click 1 lần → chọn truyện.
> - `mouseDoubleClickEvent`: Xử lý nhấp đúp → mở chi tiết.
> - `set_selected`: Đổi viền khi được chọn.
> 
> Đây là ví dụ điển hình của **nguyên lý kế thừa trong OOP**: Lớp con mở rộng chức năng mà không sửa lớp cha.

---

### Câu 24: Hàm `apply_dynamic_settings()` là hàm quản lý setting trong project ở dòng 313 file main.py. Em hãy giải thích luồng xử lý của nó.
> **Gợi ý:** Hàm này em tham khảo AI hỗ trợ làm


### Câu 31: Dữ liệu được lưu trữ bằng JSON. Tại sao không dùng SQLite hoặc cơ sở dữ liệu?
> **Gợi ý:** JSON được chọn vì:
> - **Đơn giản**: Chỉ cần thư viện `json` có sẵn trong Python, không cần cài thêm gì.
> - **Dễ đọc**: Mở file bằng Notepad cũng xem được dữ liệu.
> - **Phù hợp với quy mô nhỏ** (vài chục truyện) → không cần sức mạnh của database.
> - Nhược điểm: Khi dữ liệu lớn (hàng nghìn truyện), JSON sẽ chậm vì phải đọc/ghi toàn bộ file mỗi lần thao tác.

---

### Câu 40: Nếu em có thêm thời gian, em sẽ cải thiện hoặc bổ sung tính năng gì cho ứng dụng?
> **Gợi ý:** Một số hướng phát triển thực tế:
> 1. **Tìm kiếm truyện** bằng thanh tìm kiếm trên Trang chủ.
> 2. **Phân loại truyện** theo thể loại (manga, comic, truyện tranh Việt).
> 3. **Đánh dấu truyện yêu thích** (bookmark/favorite).
> 4. **Mã hóa mật khẩu** bằng `hashlib`.
> 5. **Chuyển sang SQLite** để hiệu suất tốt hơn với dữ liệu lớn.
> 6. **Tải truyện từ internet** (web scraping) thay vì nhập thủ công.
> 7. **Đa ngôn ngữ** (i18n) hỗ trợ tiếng Anh và tiếng Việt.
> 8. **Đóng gói thành file .exe** bằng `PyInstaller` để không cần cài Python.

---

> [!TIP]
> **Mẹo luyện tập:** Hãy đọc từng câu hỏi và tự trả lời **KHÔNG nhìn gợi ý** trước. Sau đó mới mở gợi ý ra để đối chiếu. Nếu trả lời được trên 70% mà không cần gợi ý, bạn đã rất sẵn sàng cho buổi phỏng vấn rồi!

> [!IMPORTANT]
> **Lưu ý quan trọng:** Giám khảo thường không hỏi đúng y nguyên những câu này. Họ có thể hỏi **biến tấu** hoặc **đào sâu** vào một câu trả lời bạn vừa nói. Ví dụ: Nếu bạn nói "dùng JSON", họ có thể hỏi tiếp *"JSON có nhược điểm gì so với SQLite?"*. Vì vậy, hãy **hiểu bản chất** chứ không chỉ học thuộc.
