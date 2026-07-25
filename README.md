# SHOE STORE - WEBSITE BÁN GIÀY THỂ THAO (FLASK + MYSQL)

Website cửa hàng bán giày thể thao, sneaker chính hãng được phát triển trên nền tảng **Python Flask**, giao diện **Bootstrap 5**, **jQuery 3.6+**, **CSS Flexbox** và cơ sở dữ liệu **MySQL**.

---

## 📌 1. Yêu Cầu Hệ Thống & Thư Viện
- **Python**: 3.8+ (Khuyên dùng Python 3.10 hoặc 3.11)
- **Framework Frontend**: Bootstrap 5.3+ CDN, jQuery 3.6+ CDN, FontAwesome 6+ CDN
- **Kỹ thuật CSS Layout**: CSS Flexbox (`display: flex`)
- **Cơ sở dữ liệu**: MySQL Server (MySQL 8.0, XAMPP, WampServer)
- **Git**: Khởi tạo và quản lý mã nguồn

---

## 🔗 2. Git Repository & Mã Nguồn
- **GitHub Repository**: [https://github.com/war-man/DoAnWebBanGiayHtmlPython.git](https://github.com/war-man/DoAnWebBanGiayHtmlPython.git)

---

## 🛠️ 3. Hướng Dẫn Cài Đặt & Cấu Hình CSDL (MySQL)

### Bước 3.1: Khởi động MySQL Server
Mở **XAMPP Control Panel** và bấm **Start** tại mục **MySQL** (hoặc khởi động dịch vụ MySQL trên máy của bạn).

### Bước 3.2: Import File `seed_data.sql`
Có 2 cách để import cơ sở dữ liệu:

#### Cách 1: Sử dụng phpMyAdmin (Giao diện web)
1. Truy cập `http://localhost/phpmyadmin` trên trình duyệt.
2. Bấm vào tab **Import** (Nhập dữ liệu).
3. Chọn file `seed_data.sql` có sẵn trong thư mục dự án và bấm **Go** (Thực hiện).
4. Hệ thống sẽ tự động tạo database `QuanLyBanHang`, tạo toàn bộ các bảng và chèn dữ liệu mẫu giày thể thao (Nike, Adidas, Jordan, Puma, Converse, Vans).

#### Cách 2: Sử dụng Command Line (CMD / Terminal)
```bash
mysql -u root -p < seed_data.sql
```
*(Nếu MySQL không có mật khẩu root, chỉ cần ấn Enter khi được hỏi password)*

---

## ⚙️ 4. Cấu Hình Kết Nối CSDL Trong `app.py`
Mở file `app.py` và kiểm tra thông số kết nối MySQL tại dòng 19-23 phù hợp với cấu hình MySQL trên máy bạn:

```python
app.config['MYSQL_HOST'] = 'localhost'  # Server host (default: localhost)
app.config['MYSQL_USER'] = 'root'       # Username MySQL (default: root)
app.config['MYSQL_PASSWORD'] = ''       # Mật khẩu MySQL của bạn
app.config['MYSQL_DB'] = 'QuanLyBanHang' # Tên cơ sở dữ liệu
app.config['MYSQL_CURSORCLASS'] = 'DictCursor'
```

---

## 📦 5. Cài Đặt Thư Viện Python Phụ Thuộc

Mở CMD/Terminal tại thư mục dự án `QuanLyBanHang` và chạy lệnh:

```bash
pip install flask flask-mysqldb werkzeug
```

*(Nếu gặp lỗi cài đặt `flask-mysqldb` trên Windows, bạn có thể cài thêm wheel tương ứng hoặc dùng `mysql-connector-python`)*

---

## 🚀 6. Hướng Dẫn Chạy Demo Website

Chạy lệnh khởi động ứng dụng:

```bash
python app.py
```

Sau khi chạy lệnh thành công, terminal hiển thị:
```
 * Running on http://127.0.0.1:5000
```

Mở trình duyệt web bất kỳ (Chrome, Edge, Firefox) và truy cập đường dẫn:
👉 **`http://127.0.0.1:5000`**

---

## 🔑 7. Tài Khoản Demo Có Sẵn

Dự án đã được seed sẵn 2 tài khoản demo để kiểm thử nhanh:

| Loaị tài khoản | Email | Mật khẩu | Quyền hạn |
| :--- | :--- | :--- | :--- |
| **Quản trị viên (Admin)** | `admin@gmail.com` | `admin123` | Quản lý sản phẩm giày (thêm, sửa, xóa, nhập size), thương hiệu, danh mục, đơn hàng & thống kê. |
| **Khách hàng (User)** | `user@gmail.com` | `user123` | Xem web tự do, chọn size giày, thêm giỏ hàng, đặt hàng thanh toán. |

---

## ✨ 8. Các Tính Năng Nổi Bật

1. **Truy cập Tự Do**: Khách vãng lai vào trực tiếp trang chủ `http://127.0.0.1:5000` để xem danh sách sản phẩm, bộ lọc thương hiệu/giá, chi tiết giày mà **không bắt buộc đăng nhập**.
2. **Yêu cầu Đăng Nhập khi Thêm Giỏ Hàng**: Khi bấm *"THÊM GIỎ HÀNG"*, nếu chưa đăng nhập hệ thống sẽ tự động nhắc nhở và chuyển hướng tới trang Đăng nhập.
3. **Chọn Size Giày Đơn Giản**: Mỗi mẫu giày hỗ trợ chọn Size năng động (`38`, `39`, `40`, `41`, `42`, `43`). Size đã chọn được lưu vết rõ ràng vào Giỏ hàng và Chi tiết đơn hàng khi Checkout.
4. **Fallback Ảnh Mặc Định**: Tất cả sản phẩm hoặc danh mục nếu chưa có ảnh riêng sẽ tự động hiển thị hình ảnh mẫu `default_shoe.png`.
5. **Giao Diện Thể Thao Hiện Đại**: Tông màu Đen - Trắng - Cam mạnh mẽ, tối ưu hiển thị trên các thiết bị.

---
Bản quyền thuộc về **Team VH - Shoe Store 2026**.
