# 📋 20 Câu Hỏi Phản Biện – Dự Án Sneaker Vault

> **Vai trò:** Giám khảo cuộc thi lập trình ứng dụng  
> **Mục tiêu:** Đánh giá mức độ hiểu biết của thí sinh về chức năng, cách hoạt động và thiết kế tổng thể của dự án  
> **Lưu ý:** Các câu hỏi không yêu cầu đi sâu vào từng dòng code, mà tập trung vào tư duy thiết kế và hiểu biết về sản phẩm

---

## 🔹 Phần 1: Tổng quan & Ý tưởng (Câu 1–5)

### Câu 1. Ứng dụng Sneaker Vault giải quyết vấn đề gì? Đối tượng người dùng mục tiêu là ai?

> **Gợi ý trả lời:** Ứng dụng giúp quản lý bộ sưu tập giày Sneaker cá nhân, hỗ trợ thêm/sửa/xóa sản phẩm, theo dõi tồn kho và trực quan hóa dữ liệu. Đối tượng là những người yêu thích giày sneaker (sneakerhead), các cửa hàng bán giày nhỏ lẻ.

---

### Câu 2. Tại sao bạn chọn xây dựng ứng dụng Desktop thay vì ứng dụng Web hoặc Mobile? Ưu điểm và hạn chế của lựa chọn này là gì?

> **Gợi ý trả lời:** Desktop cho phép truy cập file hệ thống dễ dàng (lưu ảnh, đọc/ghi JSON), giao diện phong phú hơn với PyQt6. Hạn chế là không truy cập được từ nhiều thiết bị, không có tính năng đồng bộ online.

---

### Câu 3. Dự án của bạn sử dụng mô hình kiến trúc gì? Hãy giải thích cách các tầng (layer) phối hợp với nhau khi người dùng thêm một đôi giày mới.

> **Gợi ý trả lời:** Dự án sử dụng mô hình MVC (Model-View-Controller). Khi thêm giày: Controller (main.py) lấy dữ liệu từ form → gọi Model (SneakerDatabase.add_item) → Model kiểm tra trùng mã SKU → lưu vào file JSON qua Data IO → Controller làm mới giao diện (refresh_table_data, update_dashboard, refresh_gallery).

---

### Câu 4. Ứng dụng có những màn hình (trang) chính nào? Mỗi trang phục vụ mục đích gì?

> **Gợi ý trả lời:** 4 trang chính: (1) Trang Đăng nhập / Đăng ký – xác thực người dùng, (2) Dashboard – hiển thị thống kê tổng quan và biểu đồ, (3) Inventory (Danh sách) – quản lý CRUD giày dưới dạng thẻ lưới + form nhập liệu, (4) Gallery – hiển thị bộ sưu tập giày dạng icon trực quan.

---

### Câu 5. Dữ liệu của ứng dụng được lưu trữ ở đâu và dưới dạng gì? Tại sao bạn chọn cách lưu trữ này thay vì cơ sở dữ liệu (SQLite, MySQL...)?

> **Gợi ý trả lời:** Dữ liệu lưu dưới dạng file JSON (sneakers.json cho sản phẩm, users.json cho tài khoản). Chọn JSON vì đơn giản, dễ đọc/sửa, không cần cài đặt thêm hệ quản trị cơ sở dữ liệu. Phù hợp với quy mô nhỏ.

---

## 🔹 Phần 2: Chức năng CRUD (Câu 6–10)

### Câu 6. Mã SKU đóng vai trò gì trong ứng dụng? Điều gì xảy ra nếu người dùng thêm một đôi giày với mã SKU đã tồn tại?

> **Gợi ý trả lời:** Mã SKU là định danh duy nhất của mỗi sản phẩm giày. Nếu thêm trùng mã SKU, hệ thống sẽ từ chối và hiển thị cảnh báo "Mã SKU đã tồn tại", đảm bảo tính duy nhất của dữ liệu.

---

### Câu 7. Khi người dùng bấm nút "Edit/View" trên một thẻ giày, điều gì xảy ra? Luồng xử lý diễn ra như thế nào?

> **Gợi ý trả lời:** Dữ liệu của sản phẩm đó được load vào form nhập liệu (mã, tên, hãng, size, năm, tình trạng, số lượng, giá, ảnh). Người dùng có thể chỉnh sửa thông tin trên form rồi bấm "Cập nhật" hoặc "Xóa".

---

### Câu 8. Sau khi thực hiện thao tác Thêm, Sửa hoặc Xóa thành công, ứng dụng làm gì để đảm bảo giao diện hiển thị đúng dữ liệu mới nhất?

> **Gợi ý trả lời:** Ứng dụng gọi hàm post_crud_update, hàm này thực hiện 4 việc: (1) làm mới lưới thẻ sản phẩm, (2) cập nhật lại biểu đồ dashboard, (3) làm mới gallery, (4) xóa trắng form nhập liệu. Đảm bảo mọi nơi đều đồng bộ.

---

### Câu 9. Ứng dụng xử lý ảnh sản phẩm như thế nào? Khi người dùng chọn một ảnh từ máy tính, ảnh đó được lưu ở đâu?

> **Gợi ý trả lời:** Khi chọn ảnh, ứng dụng sao chép (copy) ảnh gốc vào thư mục `ui/images/` trong dự án. Đường dẫn tương đối (relative path) được lưu vào dữ liệu JSON, giúp ảnh luôn khả dụng khi mở lại ứng dụng.

---

### Câu 10. Ứng dụng có chức năng tìm kiếm và lọc sản phẩm không? Hoạt động của nó như thế nào?

> **Gợi ý trả lời:** Có. Người dùng có thể: (1) Tìm kiếm theo mã SKU hoặc tên giày bằng ô tìm kiếm – kết quả lọc theo thời gian thực khi gõ, (2) Lọc theo hãng giày bằng combobox – hiển thị chỉ sản phẩm thuộc hãng đã chọn. Hai bộ lọc hoạt động đồng thời.

---

## 🔹 Phần 3: Dashboard & Trực quan hóa (Câu 11–13)

### Câu 11. Trang Dashboard hiển thị những thông tin thống kê nào? Các con số này được tính toán từ đâu?

> **Gợi ý trả lời:** Dashboard hiển thị: (1) Tổng số lượng giày (tổng cộng số lượng tất cả sản phẩm), (2) Tổng giá trị kho hàng (giá × số lượng của mỗi sản phẩm). Các con số được tính trực tiếp từ danh sách đối tượng SneakerItem trong bộ nhớ.

---

### Câu 12. Biểu đồ trên Dashboard gồm những loại nào? Chúng thể hiện thông tin gì?

> **Gợi ý trả lời:** Có 2 loại biểu đồ: (1) Biểu đồ tròn (Pie chart) – thể hiện tỷ lệ phân bổ sản phẩm theo từng hãng giày, (2) Biểu đồ cột (Bar chart) – thể hiện số lượng tồn kho của từng hãng. Cả hai được vẽ bằng thư viện Matplotlib.

---

### Câu 13. Biểu đồ có tự động cập nhật khi dữ liệu thay đổi không? Nếu có thì cơ chế cập nhật là gì?

> **Gợi ý trả lời:** Có. Mỗi khi thực hiện thao tác CRUD thành công, hàm post_crud_update sẽ gọi lại update_dashboard_stats. Hàm này xóa biểu đồ cũ, tính toán lại dữ liệu từ danh sách sản phẩm hiện tại, rồi vẽ lại biểu đồ mới hoàn toàn.

---

## 🔹 Phần 4: Đăng nhập & Bảo mật (Câu 14–16)

### Câu 14. Hệ thống đăng nhập / đăng ký hoạt động như thế nào? Thông tin tài khoản được lưu ở đâu?

> **Gợi ý trả lời:** Người dùng nhập username và password. Hệ thống đọc file users.json, so khớp username và password. Nếu đúng, chuyển sang màn hình Dashboard. Nếu sai, hiển thị thông báo lỗi. Tài khoản mới được thêm vào file users.json khi đăng ký.

---

### Câu 15. Mật khẩu trong ứng dụng có được mã hóa (hash) trước khi lưu không? Nếu không, bạn nhận thức được rủi ro gì?

> **Gợi ý trả lời:** Hiện tại mật khẩu được lưu dưới dạng plain text (văn bản thuần) trong file JSON. Đây là rủi ro bảo mật lớn vì bất kỳ ai truy cập được file users.json đều đọc được mật khẩu. Cải thiện: nên sử dụng hàm hash (ví dụ bcrypt, hashlib) để mã hóa trước khi lưu.

---

### Câu 16. Khi người dùng đăng xuất, ứng dụng xử lý như thế nào? Có đảm bảo an toàn phiên làm việc không?

> **Gợi ý trả lời:** Khi đăng xuất, ứng dụng chuyển về màn hình đăng nhập và xóa nội dung các ô nhập username/password. Tuy nhiên, chưa có cơ chế quản lý session chuyên sâu (không có token, không có timeout tự động đăng xuất).

---

## 🔹 Phần 5: Giao diện & Trải nghiệm người dùng (Câu 17–18)

### Câu 17. Giao diện ứng dụng được thiết kế bằng công cụ gì? Phong cách thiết kế (design style) là gì và tại sao bạn chọn phong cách đó?

> **Gợi ý trả lời:** Giao diện thiết kế bằng Qt Designer, lưu trong file main_window.ui. Phong cách Glassmorphism (tối, hiệu ứng kính mờ, bo góc, tông màu neon cyan #00e5ff kết hợp nền tối #1e1e2d). Chọn phong cách này vì hiện đại, phù hợp với chủ đề sneaker – thời trang và trẻ trung.

---

### Câu 18. Ứng dụng có hỗ trợ Responsive (tự điều chỉnh giao diện khi thay đổi kích thước cửa sổ) không? Cơ chế hoạt động ra sao?

> **Gợi ý trả lời:** Có. Khi kéo giãn cửa sổ, sự kiện resizeEvent được kích hoạt. Sử dụng QTimer (debounce 200ms) để tránh tính toán quá nhiều lần. Hàm handle_resize tính toán lại số cột tối đa hiển thị được dựa trên chiều rộng cửa sổ, sau đó vẽ lại lưới thẻ sản phẩm.

---

## 🔹 Phần 6: Hạn chế & Hướng phát triển (Câu 19–20)

### Câu 19. Theo bạn, dự án hiện tại có những hạn chế gì? Nếu có thêm thời gian, bạn sẽ cải thiện hoặc bổ sung tính năng nào?

> **Gợi ý trả lời:** Một số hạn chế: (1) Mật khẩu lưu plain text, chưa bảo mật, (2) Dữ liệu JSON không phù hợp khi dữ liệu lớn, nên chuyển sang SQLite, (3) Chưa có phân quyền người dùng (admin/user), (4) Chưa hỗ trợ xuất báo cáo, (5) Không có chức năng sao lưu/phục hồi dữ liệu. Cải thiện: mã hóa mật khẩu, dùng SQLite, thêm export PDF/Excel, thêm chức năng sắp xếp danh sách.

---

### Câu 20. Nếu có hai người cùng sử dụng ứng dụng trên hai máy tính khác nhau và cùng truy cập chung một file dữ liệu, điều gì có thể xảy ra? Bạn sẽ giải quyết vấn đề này như thế nào?

> **Gợi ý trả lời:** Có thể xảy ra xung đột dữ liệu (data conflict) – người này ghi đè lên thay đổi của người kia vì file JSON được đọc/ghi toàn bộ mỗi lần. Giải pháp: chuyển sang kiến trúc Client-Server với cơ sở dữ liệu tập trung (ví dụ: API backend + database), hoặc sử dụng file locking để tránh ghi đè đồng thời.

---

> *📌 Tài liệu này được tạo với mục đích chuẩn bị cho phần phản biện dự án thi lập trình.*
