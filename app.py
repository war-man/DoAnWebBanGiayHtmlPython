from flask import Flask, render_template, request, redirect, url_for, flash, session,  jsonify
import hashlib
from werkzeug.security import check_password_hash
import os
from flask_mysqldb import MySQL
import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from werkzeug.utils import secure_filename
from flask import Flask, send_from_directory
import mimetypes

mimetypes.add_type('text/css', '.css')

app = Flask(__name__)

# Cấu hình kết nối CSDL MySQL
app.config['MYSQL_HOST'] = 'localhost'  # Thay bằng host của bạn (vd: '127.0.0.1')
app.config['MYSQL_USER'] = 'root'       # Tên user MySQL của bạn
app.config['MYSQL_PASSWORD'] = 'Password@123'  # Mật khẩu MySQL
app.config['MYSQL_DB'] = 'quanlybanhang'         # Tên database
app.config['MYSQL_CURSORCLASS'] = 'DictCursor'

mysql = MySQL(app)
app.secret_key = os.urandom(24)  # Tạo secret_key ngẫu nhiên

# Route cho trang chủ
@app.route('/')
def home():
    return redirect(url_for('trangchu'))  # Chuyển hướng trực tiếp đến trang chủ người dùng

# Route cho trang danh mục (Hiển thị, Tìm kiếm, Thêm mới danh mục)
@app.route('/danhmuc', methods=['GET', 'POST'])
def danhmuc():
    cursor = mysql.connection.cursor()

    if request.method == 'POST':
        # Thêm mới danh mục nếu có TenLoai trong form
        if 'TenLoai' in request.form and request.form.get('TenLoai').strip():
            ten_loai = request.form.get('TenLoai').strip()
            anh_loai_file = request.files.get('AnhLoai')
            
            anh_loai_filename = 'cat_thethao.png'  # Ảnh mặc định nếu người dùng không chọn hình
            if anh_loai_file and anh_loai_file.filename != '':
                filename = secure_filename(anh_loai_file.filename)
                upload_folder = os.path.join(app.static_folder, 'img')
                if not os.path.exists(upload_folder):
                    os.makedirs(upload_folder)
                anh_loai_file.save(os.path.join(upload_folder, filename))
                anh_loai_filename = filename

            cursor.execute(
                "INSERT INTO LoaiSanPham (TenLoai, AnhLoai) VALUES (%s, %s)",
                (ten_loai, anh_loai_filename)
            )
            mysql.connection.commit()
            flash('Thêm danh mục mới thành công!', 'success')
            cursor.close()
            return redirect(url_for('danhmuc'))

        # Lấy từ khóa tìm kiếm
        search_keyword = request.form.get('search', '').strip()
        if search_keyword:
            cursor.execute("SELECT * FROM LoaiSanPham WHERE TenLoai LIKE %s ORDER BY MaLoai DESC", (f"%{search_keyword}%",))
        else:
            cursor.execute("SELECT * FROM LoaiSanPham ORDER BY MaLoai DESC")
    else:
        cursor.execute("SELECT * FROM LoaiSanPham ORDER BY MaLoai DESC")

    danh_muc = cursor.fetchall()
    cursor.close()
    return render_template('admin/danhmuc.html', danh_muc=danh_muc)

# Route cho sửa danh mục
@app.route('/edit_danhmuc/<int:id>', methods=['GET', 'POST'])
def edit_danhmuc(id):
    cursor = mysql.connection.cursor()

    if request.method == 'GET':
        cursor.execute("SELECT * FROM LoaiSanPham WHERE MaLoai = %s", (id,))
        danh_muc = cursor.fetchone()
        cursor.close()

        if not danh_muc:
            flash('Danh mục không tồn tại!', 'danger')
            return redirect(url_for('danhmuc'))

        return render_template('admin/edit_danhmuc.html', danh_muc=danh_muc)

    elif request.method == 'POST':
        ten_loai = request.form.get('TenLoai', '').strip()
        anh_loai = request.files.get('AnhLoai')

        if anh_loai and anh_loai.filename != '':
            filename = secure_filename(anh_loai.filename)
            filepath = os.path.join(app.static_folder, 'img', filename)
            anh_loai.save(filepath)
        else:
            cursor.execute("SELECT AnhLoai FROM LoaiSanPham WHERE MaLoai = %s", (id,))
            old_image = cursor.fetchone()
            filename = old_image['AnhLoai'] if old_image and old_image.get('AnhLoai') else 'cat_thethao.png'

        cursor.execute("""
            UPDATE LoaiSanPham
            SET TenLoai = %s, AnhLoai = %s
            WHERE MaLoai = %s
        """, (ten_loai, filename, id))

        mysql.connection.commit()
        cursor.close()
        flash('Cập nhật danh mục thành công!', 'success')
        return redirect(url_for('danhmuc'))

# Route xóa danh mục
@app.route('/delete_danhmuc/<int:id>', methods=['GET', 'POST'])
def delete_danhmuc(id):
    cursor = mysql.connection.cursor()
    try:
        query = "DELETE FROM LoaiSanPham WHERE MaLoai = %s"
        cursor.execute(query, (id,))
        mysql.connection.commit()
        flash('Đã xóa danh mục thành công!', 'success')
    except Exception as e:
        mysql.connection.rollback()
        flash('Không thể xóa danh mục này do đang có sản phẩm thuộc danh mục!', 'danger')
        print(f"Lỗi xóa danh mục: {e}")
    finally:
        cursor.close()
    return redirect(url_for('danhmuc'))

#Route cho trang load thương hiệu 
@app.route('/thuonghieu', methods=['GET', 'POST'])
def thuonghieu():
    cursor = mysql.connection.cursor()

    # Tìm kiếm
    search_query = request.form.get('search', '')
    if search_query:
        cursor.execute("SELECT * FROM ThuongHieu WHERE TenTH LIKE %s", ('%' + search_query + '%',))
    else:
        cursor.execute("SELECT * FROM ThuongHieu")

    thuong_hieu = cursor.fetchall()
    cursor.close()

    # Thêm thương hiệu
    if request.method == 'POST' and 'TenTH' in request.form:
        ten_th = request.form['TenTH']
        try:
            cursor = mysql.connection.cursor()
            cursor.execute("INSERT INTO ThuongHieu (TenTH) VALUES (%s)", (ten_th,))
            mysql.connection.commit()

            # Success message after adding the brand
            flash('Thêm thương hiệu thành công!', 'success')
            cursor.close()
        except Exception as e:
            # Handle error if the insert fails
            flash('Không thể thêm thương hiệu. Đã có lỗi xảy ra.', 'danger')
            cursor.close()

        return redirect(url_for('thuonghieu'))

    return render_template('admin/thuonghieu.html', thuong_hieu=thuong_hieu, search_query=search_query)

# Route cho trang sửa thương hiệu
@app.route('/edit_thuonghieu/<int:id>', methods=['GET', 'POST'])
@app.route('/thuonghieu/sua/<int:id>', methods=['GET', 'POST'])
def edit_thuonghieu(id):
    cursor = mysql.connection.cursor()
    if request.method == 'POST':
        ten_th = request.form.get('TenTH')
        cursor.execute("UPDATE ThuongHieu SET TenTH = %s WHERE MaTH = %s", (ten_th, id))
        mysql.connection.commit()
        cursor.close()
        flash('Cập nhật thương hiệu thành công!', 'success')
        return redirect(url_for('thuonghieu'))
    
    cursor.execute("SELECT * FROM ThuongHieu WHERE MaTH = %s", (id,))
    thuong_hieu = cursor.fetchone()
    cursor.close()
    if not thuong_hieu:
        flash('Không tìm thấy thương hiệu!', 'danger')
        return redirect(url_for('thuonghieu'))
    return render_template('admin/edit_thuonghieu.html', thuong_hieu=thuong_hieu)

# Route cho trang xóa thương hiệu
@app.route('/delete_thuonghieu/<int:id>', methods=['GET', 'POST'])
@app.route('/thuonghieu/xoa/<int:id>', methods=['GET', 'POST'])
def delete_thuonghieu(id):
    cursor = mysql.connection.cursor()
    cursor.execute("DELETE FROM ThuongHieu WHERE MaTH = %s", (id,))
    mysql.connection.commit()
    cursor.close()
    flash('Xóa thương hiệu thành công!', 'success')
    return redirect(url_for('thuonghieu'))

#Route cho trang load sản phẩm 
@app.route('/sanpham', methods=['GET', 'POST'])
def sanpham():
    cursor = mysql.connection.cursor()

    # Xử lý khi form thêm sản phẩm được gửi đi
    if request.method == 'POST':
        # Nhận dữ liệu từ form
        ten_sp = request.form['TenSP']
        gia = request.form['Gia']
        so_luong = request.form['SoLuong']
        size = request.form.get('Size', '38, 39, 40, 41, 42, 43')
        mo_ta = request.form['MoTa']
        ma_loai = request.form['MaLoai']
        ma_th = request.form['MaTH']
        
        # Xử lý upload hình ảnh
        anh_sp = request.files['AnhSP'].filename if 'AnhSP' in request.files and request.files['AnhSP'].filename else 'default_shoe.png'
        if anh_sp and anh_sp != 'default_shoe.png':
            request.files['AnhSP'].save(os.path.join('static', 'img', anh_sp))

        # Thêm sản phẩm mới vào database
        cursor.execute("""
            INSERT INTO SanPham (TenSP, Gia, SoLuong, Size, MoTa, MaLoai, MaTH, AnhSP)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (ten_sp, gia, so_luong, size, mo_ta, ma_loai, ma_th, anh_sp))
        mysql.connection.commit()
        flash('Sản phẩm đã được thêm thành công!', 'success')
        return redirect(url_for('sanpham'))

    # Lọc sản phẩm dựa trên yêu cầu và tìm kiếm
    filters = []
    params = []
    
    # Lọc theo thương hiệu
    if request.args.get('thuonghieu'):
        filters.append("SanPham.MaTH = %s")
        params.append(request.args.get('thuonghieu'))
    
    # Lọc theo loại sản phẩm
    if request.args.get('loaisanpham'):
        filters.append("SanPham.MaLoai = %s")
        params.append(request.args.get('loaisanpham'))

    # Thêm điều kiện tìm kiếm vào query
    if request.args.get('search'):
        filters.append("SanPham.TenSP LIKE %s")
        params.append(f"%{request.args.get('search')}%")
    
    # Truy vấn sản phẩm
    query = """
        SELECT SanPham.MaSP, SanPham.TenSP, SanPham.Gia, SanPham.SoLuong, SanPham.Size, 
               SanPham.AnhSP, SanPham.MoTa, 
               LoaiSanPham.TenLoai, 
               ThuongHieu.TenTH
        FROM SanPham
        JOIN LoaiSanPham ON SanPham.MaLoai = LoaiSanPham.MaLoai
        JOIN ThuongHieu ON SanPham.MaTH = ThuongHieu.MaTH
    """
    
    if filters:
        query += " WHERE " + " AND ".join(filters)
    
    cursor.execute(query, params)
    san_pham = cursor.fetchall()

    # Lấy danh mục và thương hiệu
    cursor.execute("SELECT * FROM LoaiSanPham")
    loai_san_pham = cursor.fetchall()

    cursor.execute("SELECT * FROM ThuongHieu")
    thuong_hieu = cursor.fetchall()

    cursor.close()

    # Render giao diện
    return render_template('admin/sanpham.html', san_pham=san_pham, loai_san_pham=loai_san_pham, thuong_hieu=thuong_hieu)

#Route cho trang sửa sản phẩm 
@app.route('/edit_sanpham/<int:id>', methods=['GET', 'POST'])
def edit_sanpham(id):
    cursor = mysql.connection.cursor()

    if request.method == 'POST':
        # Get data from the form
        ten_sp = request.form.get('TenSP')
        ma_loai = request.form.get('MaLoai')
        ma_th = request.form.get('MaTH')
        gia = request.form.get('Gia')
        so_luong = request.form.get('SoLuong')
        size = request.form.get('Size', '38, 39, 40, 41, 42, 43')
        mo_ta = request.form.get('MoTa')
        anh_sp = request.files.get('AnhSP')  # Optional image upload

        # Check if a new image is uploaded
        if anh_sp and anh_sp.filename != '':
            filename = anh_sp.filename
            filepath = os.path.join('static', 'img', filename)
            anh_sp.save(filepath)
        else:
            # Get current image if no new image is uploaded
            cursor.execute("SELECT AnhSP FROM SanPham WHERE MaSP = %s", (id,))
            row = cursor.fetchone()
            filename = row['AnhSP'] if isinstance(row, dict) and 'AnhSP' in row else (row[0] if row else 'default_shoe.png')

        # Update the product
        cursor.execute("""
            UPDATE SanPham 
            SET TenSP = %s, MaLoai = %s, MaTH = %s, Gia = %s, SoLuong = %s, Size = %s, MoTa = %s, AnhSP = %s
            WHERE MaSP = %s
        """, (ten_sp, ma_loai, ma_th, gia, so_luong, size, mo_ta, filename, id))
        mysql.connection.commit()
        flash('Sản phẩm đã được cập nhật thành công!', 'success')
        return redirect(url_for('sanpham'))

    # If GET request, retrieve current product data
    cursor.execute("""
        SELECT SanPham.MaSP, SanPham.TenSP, SanPham.Gia, SanPham.SoLuong, SanPham.Size, 
               SanPham.AnhSP, SanPham.MoTa, SanPham.MaLoai, SanPham.MaTH,
               LoaiSanPham.TenLoai, ThuongHieu.TenTH
        FROM SanPham
        JOIN LoaiSanPham ON SanPham.MaLoai = LoaiSanPham.MaLoai
        JOIN ThuongHieu ON SanPham.MaTH = ThuongHieu.MaTH
        WHERE SanPham.MaSP = %s
    """, (id,))
    san_pham = cursor.fetchone()

    # Get list of categories and brands
    cursor.execute("SELECT * FROM LoaiSanPham")
    loai_san_pham = cursor.fetchall()

    cursor.execute("SELECT * FROM ThuongHieu")
    thuong_hieu = cursor.fetchall()

    cursor.close()

    return render_template(
        'admin/edit_sanpham.html',
        san_pham=san_pham,
        loai_san_pham=loai_san_pham,
        thuong_hieu=thuong_hieu
    )

#Route cho form xóa sản phẩm 
@app.route('/delete_sanpham/<int:id>', methods=['GET'])
def delete_sanpham(id):
    try:
        cursor = mysql.connection.cursor()

        # Delete the product from the database using the ID
        cursor.execute("DELETE FROM SanPham WHERE MaSP = %s", (id,))
        mysql.connection.commit()

        # Check if any rows were deleted
        if cursor.rowcount > 0:
            flash('Sản phẩm đã được xóa thành công!', 'success')  # Success message
        else:
            flash('Không tìm thấy sản phẩm để xóa.', 'danger')  # Failure message

        cursor.close()
    except Exception as e:
        flash('Đã có lỗi xảy ra. Vui lòng thử lại.', 'danger')  # Generic error message

    return redirect(url_for('sanpham'))  # Redirect to the product list page

# Route cho trang load tài khoản  
@app.route('/taikhoan', methods=['GET', 'POST'])
def taikhoan():
    cursor = mysql.connection.cursor()
    search = request.form.get('search', '')  # Lấy từ khóa tìm kiếm (nếu có)
    
    # Xử lý tìm kiếm
    if search:
        cursor.execute(""" 
            SELECT TaiKhoan.MaTaiKhoan, 
                   TaiKhoan.Username, 
                   TaiKhoan.Email, 
                   TaiKhoan.Password, 
                   TaiKhoan.NgayTao, 
                   TaiKhoan.HoTen, 
                   VaiTro.TenVaiTro
            FROM TaiKhoan
            JOIN VaiTro ON TaiKhoan.MaVaiTro = VaiTro.MaVaiTro
            WHERE TaiKhoan.Username LIKE %s
        """, ('%' + search + '%',))  # Tìm kiếm gần đúng
    else:
        cursor.execute("""
            SELECT TaiKhoan.MaTaiKhoan, 
                   TaiKhoan.Username, 
                   TaiKhoan.Email, 
                   TaiKhoan.Password, 
                   TaiKhoan.NgayTao, 
                   TaiKhoan.HoTen, 
                   VaiTro.TenVaiTro
            FROM TaiKhoan
            JOIN VaiTro ON TaiKhoan.MaVaiTro = VaiTro.MaVaiTro
        """)
    
    tai_khoan = cursor.fetchall()

    # Lấy danh sách vai trò
    cursor.execute("SELECT MaVaiTro, TenVaiTro FROM VaiTro")
    vai_tro = cursor.fetchall()

    cursor.close()

    return render_template('admin/taikhoan.html', tai_khoan=tai_khoan, vai_tro=vai_tro)

# Route cho trang cập nhật vai trò 
@app.route('/update_role/<int:id>', methods=['GET', 'POST'])
def update_role(id):
    cursor = mysql.connection.cursor()

    # Get user account information
    cursor.execute("""
        SELECT TaiKhoan.MaTaiKhoan, 
               TaiKhoan.MaVaiTro,
               VaiTro.TenVaiTro
        FROM TaiKhoan
        JOIN VaiTro ON TaiKhoan.MaVaiTro = VaiTro.MaVaiTro
        WHERE TaiKhoan.MaTaiKhoan = %s
    """, (id,))
    tai_khoan = cursor.fetchone()  # Get the specific account

    # Get all available roles
    cursor.execute("SELECT MaVaiTro, TenVaiTro FROM VaiTro")
    vai_tro = cursor.fetchall()

    cursor.close()

    if request.method == 'POST':
        try:
            # Get the selected role from the form
            ma_vai_tro = request.form['ma_vai_tro']

            # Update the user's role
            cursor = mysql.connection.cursor()
            cursor.execute("""
                UPDATE TaiKhoan
                SET MaVaiTro = %s
                WHERE MaTaiKhoan = %s
            """, (ma_vai_tro, id))
            mysql.connection.commit()
            cursor.close()

            # Flash success message
            flash('Vai trò được cập nhật thành công!', 'success')
        except Exception as e:
            # Flash error message
            flash('Không thể cập nhật được vai trò! Vui lòng thử lại sau.', 'danger')

        # Redirect back to the account management page
        return redirect(url_for('taikhoan'))

    return render_template('admin/update_role.html', tai_khoan=tai_khoan, vai_tro=vai_tro)

# Route cho trang xóa tài khoản
@app.route('/taikhoan/delete/<int:id>', methods=['POST'])
def delete_taikhoan(id):
    try:
        cursor = mysql.connection.cursor()
        cursor.execute("DELETE FROM TaiKhoan WHERE MaTaiKhoan = %s", (id,))
        mysql.connection.commit()
        cursor.close()

        # Flash success message in Vietnamese
        flash('Tài khoản đã được xóa thành công!', 'success')
    except Exception as e:
        # Flash error message in Vietnamese
        flash('Không thể xóa tài khoản. Vui lòng thử lại sau.', 'danger')

    return redirect(url_for('taikhoan'))

#Route cho trang đơn hàng
@app.route('/donhang')
def donhang():
    cursor = mysql.connection.cursor()  # Use the cursor provided by Flask-MySQL
    
    search = request.args.get('search', '').strip()  # Lấy từ khóa tìm kiếm từ tham số GET trong URL
    filters = []
    params = []

    # Nếu có từ khóa tìm kiếm, thêm các điều kiện vào câu truy vấn
    if search:
        filters.append("""
            DonHang.MaDH LIKE %s OR
            DonHang.HoTen LIKE %s OR
            DonHang.DiaChi LIKE %s OR
            DonHang.PhuongThucThanhToan LIKE %s OR
            DonHang.TrangThai LIKE %s
        """)
        search_term = f"%{search}%"
        params.extend([search_term] * 5)  # Áp dụng từ khóa tìm kiếm vào tất cả các trường

    # Câu truy vấn cơ bản để lấy đơn hàng
    query = """
        SELECT MaDH, HoTen, DiaChi, NgayDatHang, PhuongThucThanhToan, TrangThai
        FROM DonHang
    """
    if filters:
        query += " WHERE " + " AND ".join(filters)

    try:
        cursor.execute(query, tuple(params))  
        don_hang_list = cursor.fetchall() 
    finally:
        cursor.close()  # Close the cursor to free up resources

    # Render giao diện với danh sách đơn hàng
    return render_template('admin/donhang.html', don_hang_list=don_hang_list)

# Route cho trang trạng thái
@app.route('/edit_status/<int:id>', methods=['GET', 'POST'])
def edit_status(id):
    cursor = mysql.connection.cursor()
    try:
        # Truy vấn thông tin đơn hàng theo MaDH
        query = "SELECT MaDH, TrangThai FROM DonHang WHERE MaDH = %s"
        cursor.execute(query, (id,))
        don_hang = cursor.fetchone()
    finally:
        cursor.close()

    if not don_hang:
        flash("Không tìm thấy đơn hàng.")
        return redirect(url_for('donhang'))

    if request.method == 'POST':
        new_status = request.form['trangthai']
        cursor = mysql.connection.cursor()
        try:
            # Cập nhật trạng thái mới cho đơn hàng
            update_query = "UPDATE DonHang SET TrangThai = %s WHERE MaDH = %s"
            cursor.execute(update_query, (new_status, id))
            mysql.connection.commit()
            flash("Trạng thái đơn hàng đã được cập nhật.")
        finally:
            cursor.close()
        
        return redirect(url_for('donhang'))  # Sau khi cập nhật, quay lại trang danh sách đơn hàng

    # Trả về form sửa trạng thái
    return render_template('admin/update_trangthai.html', don_hang=don_hang)

# Route cho trang xem chi tiết đơn hàng
@app.route('/order_detail/<int:id>')
def order_detail(id):
    cursor = mysql.connection.cursor()
    try:
        # Truy vấn thông tin đơn hàng từ bảng DonHang
        query_order = """
            SELECT MaDH, HoTen, DiaChi, NgayDatHang, PhuongThucThanhToan, TrangThai, TongTien
            FROM DonHang
            WHERE MaDH = %s
        """
        cursor.execute(query_order, (id,))
        order = cursor.fetchone()

        if not order:
            flash("Không tìm thấy đơn hàng.")
            return redirect(url_for('donhang'))  # Quay lại danh sách đơn hàng

        # Truy vấn chi tiết sản phẩm trong đơn hàng từ bảng ChiTietDonHang và SanPham
        query_details = """
            SELECT c.MaSP, s.TenSP, c.SoLuong, c.DonGia, s.AnhSP
            FROM ChiTietDonHang c
            JOIN SanPham s ON c.MaSP = s.MASP
            WHERE c.MaDH = %s
        """
        cursor.execute(query_details, (id,))
        order_details = cursor.fetchall()

    finally:
        cursor.close()

    return render_template('admin/order_detail.html', order=order, order_detail=order_details)

# Route cho trang xóa đơn hàng
@app.route('/donhang/delete/<int:id>', methods=['POST'])
def delete_donhang(id):
    cursor = mysql.connection.cursor()

    try:
        # Xóa đơn hàng từ database
        cursor.execute("DELETE FROM DonHang WHERE MaDH = %s", (id,))
        mysql.connection.commit()
        flash("Đơn hàng đã được xóa thành công!", 'success')
    except Exception as e:
        flash("Đã xảy ra lỗi khi xóa đơn hàng.", 'danger')
    finally:
        cursor.close()

    return redirect(url_for('donhang'))


#============================== Thong ke ======================================#
@app.route('/thongke')
def thongke():
    # Tạo con trỏ để thực hiện các truy vấn SQL
    cursor = mysql.connection.cursor()

    # Truy vấn tổng số đơn hàng trong tháng hiện tại
    cursor.execute("""
        SELECT COUNT(*) AS total_orders 
        FROM DonHang 
        WHERE MONTH(NgayDatHang) = MONTH(CURRENT_DATE()) 
          AND YEAR(NgayDatHang) = YEAR(CURRENT_DATE())
    """)
    total_orders = cursor.fetchone()['total_orders']

    # Truy vấn số đơn hàng đang chờ xử lý
    cursor.execute("""
        SELECT COUNT(*) AS waiting_orders 
        FROM DonHang 
        WHERE TrangThai = 'Chờ xử lý'
    """)
    waiting_orders = cursor.fetchone()['waiting_orders']

    # Truy vấn tổng doanh thu trong tháng hiện tại
    cursor.execute("""
        SELECT IFNULL(SUM(TongTien), 0) AS total_revenue 
        FROM DonHang 
        WHERE MONTH(NgayDatHang) = MONTH(CURRENT_DATE()) 
          AND YEAR(NgayDatHang) = YEAR(CURRENT_DATE())
    """)
    total_revenue = cursor.fetchone()['total_revenue']

    # Truy vấn tổng số người dùng trong hệ thống
    cursor.execute("SELECT COUNT(*) AS total_users FROM TaiKhoan")
    total_users = cursor.fetchone()['total_users']

    # Truy vấn doanh thu theo tháng trong năm hiện tại (dành cho biểu đồ cột)
    cursor.execute("""
        SELECT MONTH(NgayDatHang) AS month, IFNULL(SUM(TongTien), 0) AS revenue
        FROM DonHang 
        WHERE YEAR(NgayDatHang) = YEAR(CURRENT_DATE())
        GROUP BY MONTH(NgayDatHang)
    """)
    revenue_data = {item['month']: item['revenue'] for item in cursor.fetchall()}

    # Truy vấn số lượng sản phẩm bán được mỗi tháng trong năm hiện tại (dành cho biểu đồ đường)
    cursor.execute("""
        SELECT MONTH(DH.NgayDatHang) AS month, IFNULL(SUM(CT.Soluong), 0) AS total_quantity
        FROM DonHang DH
        JOIN ChiTietDonHang CT ON DH.MaDH = CT.Madh
        WHERE YEAR(DH.NgayDatHang) = YEAR(CURRENT_DATE())
        GROUP BY MONTH(DH.NgayDatHang)
    """)
    sales_data = {item['month']: item['total_quantity'] for item in cursor.fetchall()}

    # Đóng kết nối cơ sở dữ liệu
    cursor.close()

    # Chuẩn bị dữ liệu cho biểu đồ
    months = [str(i) for i in range(1, 13)]  # Danh sách các tháng từ 1 đến 12
    revenue = [revenue_data.get(i, 0) for i in range(1, 13)]  # Doanh thu theo tháng
    quantities = [sales_data.get(i, 0) for i in range(1, 13)]  # Số lượng bán được theo tháng

    # Trả về template với các thông tin thống kê đã được tính toán
    return render_template(
        'admin/thongke.html', 
        total_orders=total_orders, 
        waiting_orders=waiting_orders, 
        total_revenue=total_revenue, 
        total_users=total_users, 
        months=months, 
        revenue=revenue, 
        quantities=quantities
    )


#============================== Đăng nhập ======================================#
#Route đăng nhập 
@app.route('/dangnhap', methods=['GET', 'POST'])
def dangnhap():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        # Lấy thông tin tài khoản từ database
        cursor = mysql.connection.cursor()
        cursor.execute("""
            SELECT TaiKhoan.*, VaiTro.TenVaiTro 
            FROM TaiKhoan 
            JOIN VaiTro ON TaiKhoan.MaVaiTro = VaiTro.MaVaiTro
            WHERE Email = %s
        """, (email,))
        account = cursor.fetchone()

        if account and password == account['Password']:
            session['loggedin'] = True
            session['id'] = account['MaTaiKhoan']
            session['username'] = account['Username']
            session['role'] = account['TenVaiTro']
            session['email'] = account['Email']  # Store the email in the session

            if account['TenVaiTro'] == 'admin':
                return redirect(url_for('thongke'))
            elif account['TenVaiTro'] == 'user':
                return redirect(url_for('trangchu'))
        else:
            flash('Sai email hoặc mật khẩu!', 'error')

    return render_template('admin/dangnhap.html')

#Route đăng ký 
@app.route('/dangky', methods=['GET', 'POST'])
def dangky():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            flash("Mật khẩu không khớp!", "error")
            return render_template('admin/dangky.html')

        try:
            # Thêm người dùng vào database (không mã hóa mật khẩu)
            cursor = mysql.connection.cursor()
            cursor.execute("""
                INSERT INTO TaiKhoan (HoTen, Username, Password, Email, CCCD, SDT, DiaChi, MaVaiTro)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                username, username, password, email, 
                '123456789012', '0123456789', 'Địa chỉ mặc định', 2
            ))
            mysql.connection.commit()
            flash("Đăng ký thành công! Bạn có thể đăng nhập ngay bây giờ.", "success")
            return redirect(url_for('dangnhap'))
        except Exception as e:
            flash("Có lỗi xảy ra hoặc tài khoản/email đã tồn tại.", "error")
            print(e)

    return render_template('admin/dangky.html')

#Hàm tạo mã OTP 
def generate_otp():
    """Hàm tạo mã OTP"""
    return f"{random.randint(0, 9999):04d}"

def send_email_otp(email):
    """Hàm gửi OTP qua email"""
    from_email = "nth08051116@gmail.com"
    from_password = "jgbq qxle grkb iqqi"
    otp = generate_otp()

    # Cấu hình email
    subject = "Mã OTP xác nhận"
    body = f"""\
    <html>
        <body>
            <p><strong>Mã OTP xác nhận:&nbsp;</strong></p>
            <p>{otp}</p>
        </body>
    </html>
    """

    msg = MIMEMultipart()
    msg['From'] = from_email
    msg['To'] = email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'html'))

    try:
        # Kết nối với SMTP server
        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            server.starttls()  # Bật chế độ mã hóa
            server.login(from_email, from_password)
            server.sendmail(from_email, email, msg.as_string())
        return otp
    except Exception as e:
        print(f"Lỗi khi gửi email: {e}")
        return None

@app.route('/CheckLossPassEmail', methods=['POST'])
def check_loss_pass_email():
    """Route kiểm tra và gửi OTP đến email"""
    data = request.json
    email = data.get('lossPassEmail')

    if not email:
        return jsonify({'status': 'error', 'message': 'Email không được để trống!'}), 400

    # TODO: Thêm logic kiểm tra email có tồn tại trong database
    # Giả sử email luôn hợp lệ trong ví dụ này
    otp = send_email_otp(email)
    if otp:
        # Lưu OTP vào session
        session['otp'] = otp
        session['email'] = email
        return jsonify({'status': 'success', 'message': 'Mã OTP đã được gửi đến email của bạn!'})
    else:
        return jsonify({'status': 'error', 'message': 'Không thể gửi email. Vui lòng thử lại sau!'}), 500

#Hàm đổi mật khẩu 
@app.route('/ResetPassword', methods=['POST'])
def reset_password():
    data = request.json
    new_password = data.get('newPassword')
    
    # Kiểm tra mật khẩu hợp lệ
    if not new_password or len(new_password) < 8:
        return jsonify({"status": "error", "message": "Mật khẩu phải có ít nhất 8 ký tự."}), 400
    
    # Lấy email từ session (sau khi người dùng xác thực OTP)
    email = session.get('email')
    if not email:
        return jsonify({"status": "error", "message": "Không xác định được người dùng. Vui lòng thử lại!"}), 400

    # Kết nối cơ sở dữ liệu và cập nhật mật khẩu
    try:
        cursor = mysql.connection.cursor()

        # Cập nhật mật khẩu người dùng dựa trên email
        cursor.execute("UPDATE TaiKhoan SET Password = %s WHERE Email = %s", (new_password, email))
        mysql.connection.commit()  # Lưu thay đổi

        cursor.close()
        return jsonify({"status": "success", "message": "Mật khẩu đã được cập nhật thành công!"})
    except Exception as e:
        mysql.connection.rollback()  # Quay lại nếu có lỗi
        cursor.close()
        return jsonify({"status": "error", "message": f"Lỗi khi cập nhật mật khẩu: {str(e)}"}), 500

#Route đăng xuất 
@app.route('/dangxuat')
def dangxuat():
    # Xóa thông tin đăng nhập khỏi session
    session.pop('loggedin', None)
    session.pop('id', None)
    session.pop('username', None)
    session.pop('role', None)

    # Chuyển hướng người dùng về trang đăng nhập
    return redirect(url_for('dangnhap'))

#============================== User ==========================================#
# Route cho trang danh mục tronng trang chủ
@app.route('/trangchu', methods=['GET', 'POST'])
def trangchu():
    cursor = mysql.connection.cursor()
    
    # Initialize variables for products and categories
    san_pham = []
    danh_muc = []
    search_keyword = ''
    sort_order = ''
    selected_danhmuc_id = request.args.get('danhmuc_id')  # Lấy ID danh mục từ query string

    # Fetch all categories (danh mục luôn hiển thị)
    cursor.execute("SELECT * FROM LoaiSanPham")
    danh_muc = cursor.fetchall()

    # Base query for products
    query_sanpham = "SELECT * FROM SanPham WHERE 1=1"
    params = []

    # Handle search keyword
    if request.method == 'POST':
        search_keyword = request.form.get('search', '').strip()
        if search_keyword:
            query_sanpham += " AND TenSP LIKE %s"
            params.append(f"%{search_keyword}%")
    else:
        # Default search condition
        query_sanpham += " AND TenSP LIKE %s"
        params.append("%")

    # Handle selected category (filter by category if selected)
    if selected_danhmuc_id:
        query_sanpham += " AND MaLoai = %s"
        params.append(selected_danhmuc_id)

    # Handle sort order
    sort_order = request.form.get('sortOrder', '').strip() if request.method == 'POST' else ''
    if sort_order == 'az':
        query_sanpham += " ORDER BY TenSP ASC"
    elif sort_order == 'za':
        query_sanpham += " ORDER BY TenSP DESC"
    elif sort_order == 'price-asc':
        query_sanpham += " ORDER BY Gia ASC"
    elif sort_order == 'price-desc':
        query_sanpham += " ORDER BY Gia DESC"

    # Fetch products based on the constructed query
    cursor.execute(query_sanpham, tuple(params))
    san_pham = cursor.fetchall()

    cursor.close()

    # Render template with all variables
    return render_template(
        'user/trangchu.html',
        san_pham=san_pham,
        danh_muc=danh_muc,
        search_keyword=search_keyword,
        sort_order=sort_order,
        selected_danhmuc_id=selected_danhmuc_id
    )

# Route cho trang sản phẩm nguoi dung 
@app.route('/sanphamus', methods=['GET', 'POST'])
def sanphamus():
    conn = mysql.connection
    cursor = conn.cursor()

    # Truy vấn đầy đủ MaSP, TenSP, Gia, SoLuong, Size, AnhSP, MoTa, MaLoai, MaTH
    cursor.execute("""
        SELECT SanPham.MaSP, SanPham.TenSP, SanPham.Gia, SanPham.SoLuong, SanPham.Size, SanPham.AnhSP, SanPham.MoTa, 
               SanPham.MaLoai, SanPham.MaTH, LoaiSanPham.TenLoai, ThuongHieu.TenTH
        FROM SanPham
        LEFT JOIN LoaiSanPham ON SanPham.MaLoai = LoaiSanPham.MaLoai
        LEFT JOIN ThuongHieu ON SanPham.MaTH = ThuongHieu.MaTH
        ORDER BY SanPham.MaSP DESC
    """)
    products = cursor.fetchall()

    cursor.execute("SELECT * FROM ThuongHieu")
    brands = cursor.fetchall()

    cursor.execute("SELECT * FROM LoaiSanPham")
    categories = cursor.fetchall()

    cursor.close()

    return render_template('user/sanphamus.html', products=products, brands=brands, categories=categories)

# Route cho trang chi tiết sản phẩm 
@app.route('/sanpham/<int:masp>')
def chitiet_sanpham(masp):
    try:
        # Lấy chi tiết sản phẩm từ CSDL
        cursor = mysql.connection.cursor()
        cursor.execute("""
            SELECT sp.MaSP, sp.TenSP, sp.Gia, sp.SoLuong, sp.Size, sp.AnhSP, sp.MoTa, lsp.TenLoai, th.TenTH, sp.MaLoai, sp.MaTH 
            FROM SanPham sp
            LEFT JOIN LoaiSanPham lsp ON sp.MaLoai = lsp.MaLoai
            LEFT JOIN ThuongHieu th ON sp.MaTH = th.MaTH
            WHERE sp.MaSP = %s
        """, (masp,))
        sanpham = cursor.fetchone()

        if sanpham:
            # Lấy sản phẩm liên quan (cùng loại hoặc cùng thương hiệu, ngoại trừ sản phẩm hiện tại)
            cursor.execute("""
                SELECT sp.MaSP, sp.TenSP, sp.Gia, sp.AnhSP 
                FROM SanPham sp
                WHERE (sp.MaLoai = %s OR sp.MaTH = %s) AND sp.MaSP != %s
                LIMIT 4
            """, (sanpham['MaLoai'], sanpham['MaTH'], masp))
            related_products = cursor.fetchall()

            return render_template('user/sanpham_chitiet.html', 
                                   sanpham=sanpham, 
                                   related_products=related_products)
        else:
            flash("Không tìm thấy sản phẩm!", "error")
            return redirect(url_for('trangchu'))  # Trở về trang chính
    except Exception as e:
        flash("Đã xảy ra lỗi trong quá trình tải chi tiết sản phẩm.", "error")
        print(e)
        return redirect(url_for('trangchu'))

@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    # Kiểm tra xem người dùng đã đăng nhập chưa
    if not session.get('loggedin'):
        return jsonify({
            'status': 'login_required',
            'message': 'Vui lòng đăng nhập để thêm sản phẩm vào giỏ hàng!',
            'redirect': url_for('dangnhap')
        })

    masp = request.form.get('masp')
    tensp = request.form.get('tensp')
    gia = request.form.get('gia')
    anhsp = request.form.get('anhsp')
    size = request.form.get('size', '40').strip()

    try:
        gia_int = int(float(gia))
    except (ValueError, TypeError):
        return jsonify({'status': 'error', 'message': "Giá trị 'gia' không hợp lệ"}), 400

    # Kiểm tra xem sản phẩm cùng size đã có trong giỏ hàng chưa
    cart = session.get('cart', [])
    product_exists = False
    for item in cart:
        if str(item['masp']) == str(masp) and str(item.get('size', '40')) == str(size):
            product_exists = True
            item['soluong'] += 1
            break

    if not product_exists:
        cart.append({
            'masp': masp,
            'tensp': tensp,
            'gia': gia_int,
            'anhsp': anhsp,
            'soluong': 1,
            'size': size
        })

    session['cart'] = cart
    return jsonify({'status': 'success', 'cart': cart})

#Route lưu dô session cart 
@app.route('/cart')
def cart():
    cart = session.get('cart', [])
    return render_template('user/giohang.html', cart=cart)

#Route sửa số lượng lưu dô session cart 
@app.route('/update_cart', methods=['POST'])
def update_cart():
    masp = request.form.get('masp')
    size = request.form.get('size', '40')
    soluong = int(request.form.get('soluong'))

    if 'cart' in session:
        for item in session['cart']:
            if str(item['masp']) == str(masp) and str(item.get('size', '40')) == str(size):
                item['soluong'] = soluong
                item['thanh_tien'] = item['gia'] * soluong
                break
        session.modified = True

    return redirect('/cart')


#Route xóa sản phẩm khỏi session cart 
@app.route('/delete_cart_item', methods=['POST'])
def delete_cart_item():
    masp = request.form.get('masp')
    size = request.form.get('size', '40')

    if 'cart' in session:
        session['cart'] = [item for item in session['cart'] if not (str(item['masp']) == str(masp) and str(item.get('size', '40')) == str(size))]
        session.modified = True

    return jsonify({'status': 'success'})

@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    # Lấy giỏ hàng từ session
    cart = session.get('cart', [])
    user_id = session.get('user_id')  # Lấy user_id nếu đã đăng nhập

    # Tính tổng tiền từ giỏ hàng
    tong_tien = sum([item['gia'] * item['soluong'] for item in cart])

    if request.method == 'POST':
        if user_id:
            # Người dùng đã đăng nhập, lấy thông tin từ session
            tenkh = session.get('tenkh')
            diachi = session.get('diachi')
            sdt = session.get('sdt')
            email = session.get('email')
            cccd = session.get('cccd')  # Lấy CCCD từ session nếu có
        else:
            # Người dùng chưa đăng nhập, lấy thông tin từ form
            tenkh = request.form.get('tenkh')
            diachi = request.form.get('diachi')
            sdt = request.form.get('sdt')
            email = request.form.get('email')
            cccd = request.form.get('cccd')  # Lấy CCCD từ form

            if not tenkh or not diachi or not sdt or not email or not cccd:
                return jsonify({'status': 'error', 'message': 'Vui lòng điền đầy đủ thông tin!'})

        # Tạo đơn hàng mới vào bảng DonHang
        cur = mysql.connection.cursor()

        # Chèn đơn hàng vào bảng DonHang
        cur.execute("""
            INSERT INTO DonHang (HoTen, Email, SDT, DiaChi, TongTien, PhuongThucThanhToan, CCCD)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (tenkh, email, sdt, diachi, tong_tien, 'Thanh toán khi nhận hàng', cccd))

        # Lấy MaDH của đơn hàng vừa chèn
        ma_dh = cur.lastrowid

        # Chèn dữ liệu vào bảng ChiTietDonHang và cập nhật số lượng sản phẩm trong bảng SanPham
        for item in cart:
            item_size = item.get('size', '40')
            cur.execute("""
                INSERT INTO ChiTietDonHang (MaDH, MaSP, SoLuong, DonGia, Size)
                VALUES (%s, %s, %s, %s, %s)
            """, (ma_dh, item['masp'], item['soluong'], item['gia'], item_size))

            # Cập nhật số lượng sản phẩm trong bảng SanPham
            cur.execute("""
                UPDATE SanPham
                SET SoLuong = SoLuong - %s
                WHERE MaSP = %s
            """, (item['soluong'], item['masp']))

        # Commit transaction
        mysql.connection.commit()

        # Đóng cursor
        cur.close()

        # Xóa giỏ hàng sau khi đặt hàng thành công
        session.pop('cart', None)

        # Trả về thông báo thành công
        return jsonify({'status': 'success', 'message': 'Đơn hàng đã được đặt thành công!'})

    # Truyền thông tin vào template
    if user_id:
        # Lấy thông tin từ session nếu đã đăng nhập
        user_info = {
            'tenkh': session.get('tenkh'),
            'diachi': session.get('diachi'),
            'sdt': session.get('sdt'),
            'email': session.get('email'),
            'cccd': session.get('cccd')  # Thêm CCCD vào thông tin người dùng
        }
    else:
        # Không có thông tin, gửi template rỗng
        user_info = None

    return render_template('user/checkout.html', cart=cart, user_info=user_info, tong_tien=tong_tien)

#Route xem lại đơn hàng đã đặt
@app.route('/lsdonhang')
def lsdonhang():
    # Check if the user is logged in
    if 'loggedin' not in session:
        flash("You need to log in to view your orders.", "warning")
        return redirect(url_for('dangnhap'))  # Redirect to the login page if not logged in
    
    # Get the logged-in user's email
    user_email = session.get('email')  # Safely get the email from the session
    
    if not user_email:
        flash("User email not found in session.", "danger")
        return redirect(url_for('dangnhap'))  # Redirect to login if email is missing
    # Create a cursor object to execute queries
    cursor = mysql.connection.cursor()
    
    # Neu la admin hien thi tat ca don hang, neu la user hien thi theo Email
    if session.get('role') == 'admin':
        query = """
            SELECT MaDH, HoTen, DiaChi, DATE(NgayDatHang) AS NgayDatHang, PhuongThucThanhToan, TrangThai
            FROM DonHang
            ORDER BY NgayDatHang DESC
        """
        cursor.execute(query)
    else:
        query = """
            SELECT MaDH, HoTen, DiaChi, DATE(NgayDatHang) AS NgayDatHang, PhuongThucThanhToan, TrangThai
            FROM DonHang
            WHERE Email = %s
            ORDER BY NgayDatHang DESC
        """
        cursor.execute(query, (user_email,))

    don_hang_list = cursor.fetchall()
    cursor.close()
    
    return render_template('user/lsdonhang.html', don_hang_list=don_hang_list)

# Route xem lại chi tiết đơn hàng đã đặt (Hỗ trợ cả Ajax /get_order_details và GET /order-info/<id>)
@app.route('/get_order_details', methods=['GET'])
@app.route('/order-info/<int:ma_dh>', methods=['GET'])
def order_info(ma_dh=None):
    if ma_dh is None:
        ma_dh = request.args.get('order_id') or request.args.get('ma_dh')

    cur = mysql.connection.cursor()

    cur.execute("SELECT * FROM DonHang WHERE MaDH = %s", [ma_dh])
    order = cur.fetchone()

    cur.execute("""
        SELECT 
            SanPham.TenSP AS TenSP,
            ChiTietDonHang.SoLuong AS SoLuong,
            ChiTietDonHang.DonGia AS DonGia,
            ChiTietDonHang.Size AS Size,
            (ChiTietDonHang.SoLuong * ChiTietDonHang.DonGia) AS ThanhTien,
            SanPham.AnhSP AS AnhSP
        FROM ChiTietDonHang
        JOIN SanPham ON SanPham.MaSP = ChiTietDonHang.MaSP
        WHERE ChiTietDonHang.MaDH = %s
    """, [ma_dh])
    order_details = cur.fetchall()

    cur.close()

    return render_template(
        'user/order_modal_content.html',
        order=order,
        order_details=order_details
    )


#Route cho trang lien he 
@app.route('/lienhe', methods=['GET', 'POST'])
def lienhe():
   return render_template('user/lienhe.html')


# Favicon route để tránh lỗi 404 khi trình duyệt tìm favicon.ico
@app.route('/favicon.ico')
def favicon():
    return redirect(url_for('static', filename='favicon.ico'))


if __name__ == '__main__':
    app.run(debug=True)
