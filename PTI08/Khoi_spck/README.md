# Phần Mềm Quản Lý Kho Hải Sản

Chào mừng bạn đến với ứng dụng Quản Lý Kho Hải Sản! Đây là một hệ thống phần mềm được xây dựng bằng Python và PyQt6, giúp bạn dễ dàng quản lý hàng hóa, tồn kho, và lịch sử xuất/nhập hải sản.

## Các tính năng nổi bật
- **Đăng ký / Đăng nhập:** Hệ thống tài khoản nội bộ bảo mật (dữ liệu lưu tại `data/accounts.json`).
- **Quản lý danh mục hải sản:**
  - Thêm sản phẩm mới kèm hình ảnh minh họa, tự động phát sinh mã hàng hóa (ví dụ: `HS12345`).
  - *Tính năng thông minh:* Khi thêm sản phẩm, nếu tên hải sản đã có sẵn trong kho, phần mềm sẽ tự động **cộng dồn** số lượng thay vì tạo ra một sản phẩm mới.
  - Sửa thông tin (Tên, phân loại, số lượng, hình ảnh).
  - Xóa sản phẩm ra khỏi hệ thống.
- **Xuất Kho:** Cập nhật nhanh việc xuất kho hàng hóa theo số lượng (Kg). Có cảnh báo và chặn xuất kho khi số lượng hàng vượt quá số lượng tồn.
- **Lịch sử hoạt động:** Mọi thao tác xuất/nhập hàng đều được ghi log lại để theo dõi trong thời gian thực, lưu trữ tại `data/history.json`.
- **Giao diện trực quan:** Giao diện đồ họa PyQt6 với bảng dữ liệu dễ nhìn, ảnh minh họa trực quan.

## Các công nghệ sử dụng
- **Ngôn ngữ lập trình:** Python 3
- **Giao diện đồ họa (GUI):** PyQt6
- **Thiết kế giao diện:** Qt Designer (sử dụng các file `.ui`)
- **Lưu trữ dữ liệu:** JSON (đọc/ghi file cục bộ)

## Cấu trúc thư mục dữ liệu
- `data/haisan.json`: Chứa dữ liệu thông tin toàn bộ các mặt hàng hải sản.
- `data/accounts.json`: Chứa thông tin đăng nhập của người dùng.
- `data/history.json`: Chứa nhật ký lịch sử các hoạt động xuất, nhập kho.

---

## Hướng dẫn cài đặt và sử dụng

### 1. Môi trường yêu cầu
- Đảm bảo máy tính đã cài đặt **Python 3.10+**.
- Cài đặt thư viện **PyQt6** thông qua Command Prompt hoặc Terminal:


### 2. Cách khởi chạy phần mềm
⚠️ **Rất quan trọng:** Bạn phải đảm bảo đang ở thư mục gốc của dự án (thư mục chứa file `auth.py`) trước khi chạy code để phần mềm tải giao diện và dữ liệu thành công.

- Mở Terminal hoặc Command Prompt, trỏ đường dẫn tới thư mục dự án và gõ lệnh sau:
  ```bash
  python auth.py
  ```

### 3. Quy trình sử dụng cơ bản
1. **Khởi động:** Giao diện Đăng nhập sẽ hiện lên đầu tiên.
2. **Tạo tài khoản:** Chọn nút Đăng ký nếu bạn chưa có tài khoản. Hãy tạo một ID và mật khẩu để bắt đầu.
3. **Đăng nhập:** Nhập tài khoản vừa tạo để vào trang chủ (Trang Quản lý).
4. **Nhập kho hàng:** Điền Tên hải sản, chọn Phân loại, Số lượng, và Hình ảnh (tùy chọn) ở thanh nhập liệu, sau đó bấm **Thêm**.
5. **Cập nhật & Xóa:** Nhấp chuột vào một sản phẩm trên bảng để thông tin hiện lên thanh nhập liệu -> Thay đổi thông tin -> Bấm **Sửa** hoặc **Xóa**.
6. **Xuất kho nhanh:** Bấm nút **Xuất Kho** màu cam ở cột cuối cùng của bảng tương ứng với từng sản phẩm. Điền số Kg muốn xuất ra và bấm OK.

> Chúc bạn có một trải nghiệm quản lý kho chuyên nghiệp, nhẹ nhàng và hiệu quả!
