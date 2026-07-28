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
            
            anh_loai_filename = 'default_shoe.png'  # Ảnh mặc định chuẩn nếu người dùng không chọn hình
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
            filename = old_image['AnhLoai'] if old_image and old_image.get('AnhLoai') else 'default_shoe.png'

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

            # Thông báo khi thêm thương hiệu thành công
            flash('Thêm thương hiệu thành công!', 'success')
            cursor.close()
        except Exception as e:
            # Xử lý ngoại lệ nếu không thêm được thương hiệu
            flash('Không thể thêm thương hiệu. Đã có lỗi xảy ra.', 'danger')
            cursor.close()

        return redirect(url_for('thuonghieu'))

    return render_template('admin/thuonghieu.html', thuong_hieu=thuong_hieu, search_query=search_query)

# Route cho trang sửa thương hiệu
@app.route('/edit_thuonghieu/<int:id>', methods=['GET', 'POST'], endpoint='edit_thuonghieu')
@app.route('/thuonghieu/sua/<int:id>', methods=['GET', 'POST'], endpoint='thuonghieu_sua')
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
@app.route('/delete_thuonghieu/<int:id>', methods=['GET', 'POST'], endpoint='delete_thuonghieu')
@app.route('/thuonghieu/xoa/<int:id>', methods=['GET', 'POST'], endpoint='thuonghieu_xoa')
def delete_thuonghieu(id):
    cursor = mysql.connection.cursor()
    cursor.execute("DELETE FROM ThuongHieu WHERE MaTH = %s", (id,))
    mysql.connection.commit()
    cursor.close()
    flash('Xóa thương hiệu thành công!', 'success')
    return redirect(url_for('thuonghieu'))

# Route cho trang load sản phẩm 
@app.route('/sanpham', methods=['GET', 'POST'])
def sanpham():
    cursor = mysql.connection.cursor()

    # Xử lý khi form thêm sản phẩm được gửi đi
    if request.method == 'POST':
        ten_sp = request.form.get('TenSP', '').strip()
        gia = request.form.get('Gia', 0)
        so_luong = request.form.get('SoLuong', 0)
        size = request.form.get('Size', '38, 39, 40, 41, 42, 43').strip()
        mo_ta = request.form.get('MoTa', '').strip()
        ma_loai = request.form.get('MaLoai')
        ma_th = request.form.get('MaTH')
        
        # Xử lý upload hình ảnh
        anh_sp = 'default_shoe.png'
        if 'AnhSP' in request.files and request.files['AnhSP'].filename != '':
            file = request.files['AnhSP']
            filename = secure_filename(file.filename)
            upload_folder = os.path.join(app.static_folder, 'img')
            if not os.path.exists(upload_folder):
                os.makedirs(upload_folder)
            file.save(os.path.join(upload_folder, filename))
            anh_sp = filename

        cursor.execute("""
            INSERT INTO SanPham (TenSP, Gia, SoLuong, Size, MoTa, MaLoai, MaTH, AnhSP)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (ten_sp, gia, so_luong, size, mo_ta, ma_loai, ma_th, anh_sp))
        mysql.connection.commit()
        cursor.close()
        flash('Sản phẩm đã được thêm mới thành công!', 'success')
        return redirect(url_for('sanpham'))

    # Lọc sản phẩm dựa trên yêu cầu và tìm kiếm
    filters = []
    params = []
    
    if request.args.get('thuonghieu'):
        filters.append("SanPham.MaTH = %s")
        params.append(request.args.get('thuonghieu'))
    
    if request.args.get('loaisanpham'):
        filters.append("SanPham.MaLoai = %s")
        params.append(request.args.get('loaisanpham'))

    if request.args.get('search'):
        filters.append("SanPham.TenSP LIKE %s")
        params.append(f"%{request.args.get('search')}%")
    
    query = """
        SELECT SanPham.MaSP, SanPham.TenSP, SanPham.Gia, SanPham.SoLuong, SanPham.Size, 
               SanPham.AnhSP, SanPham.MoTa, SanPham.MaLoai, SanPham.MaTH,
               LoaiSanPham.TenLoai, ThuongHieu.TenTH
        FROM SanPham
        JOIN LoaiSanPham ON SanPham.MaLoai = LoaiSanPham.MaLoai
        JOIN ThuongHieu ON SanPham.MaTH = ThuongHieu.MaTH
    """
    
    if filters:
        query += " WHERE " + " AND ".join(filters)
    
    query += " ORDER BY SanPham.MaSP DESC"
    
    cursor.execute(query, params)
    san_pham = cursor.fetchall()

    cursor.execute("SELECT * FROM LoaiSanPham")
    loai_san_pham = cursor.fetchall()

    cursor.execute("SELECT * FROM ThuongHieu")
    thuong_hieu = cursor.fetchall()

    cursor.close()

    return render_template('admin/sanpham.html', san_pham=san_pham, loai_san_pham=loai_san_pham, thuong_hieu=thuong_hieu)

# Route cho trang sửa sản phẩm 
@app.route('/edit_sanpham/<int:id>', methods=['GET', 'POST'])
def edit_sanpham(id):
    cursor = mysql.connection.cursor()

    if request.method == 'POST':
        ten_sp = request.form.get('TenSP')
        ma_loai = request.form.get('MaLoai')
        ma_th = request.form.get('MaTH')
        gia = request.form.get('Gia')
        so_luong = request.form.get('SoLuong')
        size = request.form.get('Size', '38, 39, 40, 41, 42, 43')
        mo_ta = request.form.get('MoTa')
        anh_sp = request.files.get('AnhSP')

        if anh_sp and anh_sp.filename != '':
            filename = secure_filename(anh_sp.filename)
            filepath = os.path.join(app.static_folder, 'img', filename)
            anh_sp.save(filepath)
        else:
            cursor.execute("SELECT AnhSP FROM SanPham WHERE MaSP = %s", (id,))
            row = cursor.fetchone()
            filename = row['AnhSP'] if isinstance(row, dict) and row.get('AnhSP') else 'default_shoe.png'

        cursor.execute("""
            UPDATE SanPham 
            SET TenSP = %s, MaLoai = %s, MaTH = %s, Gia = %s, SoLuong = %s, Size = %s, MoTa = %s, AnhSP = %s
            WHERE MaSP = %s
        """, (ten_sp, ma_loai, ma_th, gia, so_luong, size, mo_ta, filename, id))
        mysql.connection.commit()
        cursor.close()
        flash('Sản phẩm đã được cập nhật thành công!', 'success')
        return redirect(url_for('sanpham'))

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

# Route cho form xóa sản phẩm
@app.route('/delete_sanpham/<int:id>', methods=['GET', 'POST'])
@app.route('/sanpham/delete/<int:id>', methods=['GET', 'POST'])
def delete_sanpham(id):
    try:
        cursor = mysql.connection.cursor()
        cursor.execute("DELETE FROM SanPham WHERE MaSP = %s", (id,))
        mysql.connection.commit()

        if cursor.rowcount > 0:
            flash('Sản phẩm đã được xóa thành công!', 'success')
        else:
            flash('Không tìm thấy sản phẩm để xóa.', 'danger')

        cursor.close()
    except Exception as e:
        flash('Không thể xóa sản phẩm này do đang có đơn hàng chứa sản phẩm!', 'danger')
        print(f"Lỗi xóa sản phẩm: {e}")

    return redirect(url_for('sanpham'))

# Route cho trang load tài khoản  
@app.route('/taikhoan', methods=['GET', 'POST'])
def taikhoan():
    cursor = mysql.connection.cursor()
    search = request.form.get('search', '')
    
    if search:
        cursor.execute(""" 
            SELECT TaiKhoan.MaTaiKhoan, 
                   TaiKhoan.Username, 
                   TaiKhoan.Email, 
                   TaiKhoan.SDT,
                   TaiKhoan.MaVaiTro,
                   TaiKhoan.Password, 
                   TaiKhoan.NgayTao, 
                   TaiKhoan.HoTen, 
                   VaiTro.TenVaiTro
            FROM TaiKhoan
            JOIN VaiTro ON TaiKhoan.MaVaiTro = VaiTro.MaVaiTro
            WHERE TaiKhoan.Username LIKE %s OR TaiKhoan.HoTen LIKE %s OR TaiKhoan.Email LIKE %s
        """, ('%' + search + '%', '%' + search + '%', '%' + search + '%'))
    else:
        cursor.execute("""
            SELECT TaiKhoan.MaTaiKhoan, 
                   TaiKhoan.Username, 
                   TaiKhoan.Email, 
                   TaiKhoan.SDT,
                   TaiKhoan.MaVaiTro,
                   TaiKhoan.Password, 
                   TaiKhoan.NgayTao, 
                   TaiKhoan.HoTen, 
                   VaiTro.TenVaiTro
            FROM TaiKhoan
            JOIN VaiTro ON TaiKhoan.MaVaiTro = VaiTro.MaVaiTro
            ORDER BY TaiKhoan.MaTaiKhoan DESC
        """)
    
    tai_khoan = cursor.fetchall()

    cursor.execute("SELECT MaVaiTro, TenVaiTro FROM VaiTro")
    vai_tro = cursor.fetchall()

    cursor.close()

    return render_template('admin/taikhoan.html', tai_khoan=tai_khoan, vai_tro=vai_tro)

# Route cho trang cập nhật vai trò 
@app.route('/update_role/<int:id>', methods=['GET', 'POST'])
def update_role(id):
    cursor = mysql.connection.cursor()

    cursor.execute("""
        SELECT TaiKhoan.MaTaiKhoan, 
               TaiKhoan.MaVaiTro,
               VaiTro.TenVaiTro
        FROM TaiKhoan
        JOIN VaiTro ON TaiKhoan.MaVaiTro = VaiTro.MaVaiTro
        WHERE TaiKhoan.MaTaiKhoan = %s
    """, (id,))
    tai_khoan = cursor.fetchone()

    cursor.execute("SELECT MaVaiTro, TenVaiTro FROM VaiTro")
    vai_tro = cursor.fetchall()

    cursor.close()

    if request.method == 'POST':
        try:
            ma_vai_tro = request.form['ma_vai_tro']

            cursor = mysql.connection.cursor()
            cursor.execute("""
                UPDATE TaiKhoan
                SET MaVaiTro = %s
                WHERE MaTaiKhoan = %s
            """, (ma_vai_tro, id))
            mysql.connection.commit()
            cursor.close()

            flash('Vai trò được cập nhật thành công!', 'success')
        except Exception as e:
            flash('Không thể cập nhật được vai trò! Vui lòng thử lại sau.', 'danger')

        return redirect(url_for('taikhoan'))

    return render_template('admin/update_role.html', tai_khoan=tai_khoan, vai_tro=vai_tro)

# Route cho trang xóa tài khoản
@app.route('/delete_taikhoan/<int:id>', methods=['GET', 'POST'])
@app.route('/taikhoan/delete/<int:id>', methods=['GET', 'POST'])
def delete_taikhoan(id):
    try:
        cursor = mysql.connection.cursor()
        cursor.execute("DELETE FROM TaiKhoan WHERE MaTaiKhoan = %s", (id,))
        mysql.connection.commit()
        cursor.close()

        flash('Tài khoản đã được xóa thành công!', 'success')
    except Exception as e:
        flash('Không thể xóa tài khoản. Vui lòng thử lại sau.', 'danger')

    return redirect(url_for('taikhoan'))

# Route cho trang đơn hàng
@app.route('/donhang')
def donhang():
    cursor = mysql.connection.cursor()
    
    search = request.args.get('search', '').strip()
    filters = []
    params = []

    if search:
        filters.append("""
            (DonHang.MaDH LIKE %s OR
            DonHang.HoTen LIKE %s OR
            DonHang.SDT LIKE %s OR
            DonHang.DiaChi LIKE %s OR
            DonHang.PhuongThucThanhToan LIKE %s OR
            DonHang.TrangThai LIKE %s)
        """)
        search_term = f"%{search}%"
        params.extend([search_term] * 6)

    query = """
        SELECT MaDH, HoTen, Email, SDT, DiaChi, TongTien, NgayDatHang, PhuongThucThanhToan, TrangThai
        FROM DonHang
    """
    if filters:
        query += " WHERE " + " AND ".join(filters)

    query += " ORDER BY NgayDatHang DESC"

    try:
        cursor.execute(query, tuple(params))  
        don_hang_list = cursor.fetchall() 
    finally:
        cursor.close()

    return render_template('admin/donhang.html', don_hang=don_hang_list, don_hang_list=don_hang_list)

# Route cho trang cập nhật trạng thái đơn hàng
@app.route('/update_trangthai/<int:id>', methods=['GET', 'POST'], endpoint='update_trangthai')
@app.route('/edit_status/<int:id>', methods=['GET', 'POST'], endpoint='edit_status')
def edit_status(id):
    cursor = mysql.connection.cursor()
    try:
        query = "SELECT MaDH, TrangThai FROM DonHang WHERE MaDH = %s"
        cursor.execute(query, (id,))
        don_hang = cursor.fetchone()
    finally:
        cursor.close()

    if not don_hang:
        flash("Không tìm thấy đơn hàng.", "danger")
        return redirect(url_for('donhang'))

    if request.method == 'POST':
        raw_status = request.form.get('trangthai', '').strip()
        
        # Ánh xạ giữa văn bản tiếng Việt và các giá trị ENUM cơ sở dữ liệu
        status_map = {
            'Chờ xử lý': 'Chờ xử lý',
            'Chờ Xử Lý': 'Chờ xử lý',
            'Chờ xử lý': 'Chờ xử lý',
            'DangXuLy': 'Chờ xử lý',
            'Đã xác nhận': 'Đã xác nhận',
            'Đã Xác Nhận': 'Đã xác nhận',
            'DaXacNhan': 'Đã xác nhận',
            'DaGiao': 'Đã xác nhận',
            'DangGiao': 'Đã xác nhận',
            'Hoàn thành': 'Đã xác nhận'
        }
        db_status = status_map.get(raw_status, raw_status)

        cursor = mysql.connection.cursor()
        try:
            # Thử nới rộng kiểu dữ liệu cột TrangThai để chấp nhận chuỗi độ dài lớn hơn
            try:
                cursor.execute("ALTER TABLE DonHang MODIFY COLUMN TrangThai VARCHAR(50) DEFAULT 'Chờ xử lý'")
                mysql.connection.commit()
            except Exception:
                pass

            update_query = "UPDATE DonHang SET TrangThai = %s WHERE MaDH = %s"
            cursor.execute(update_query, (db_status, id))
            mysql.connection.commit()
            flash("Trạng thái đơn hàng đã được cập nhật thành công!", "success")
        except Exception as ex:
            mysql.connection.rollback()
            try:
                # Nếu cột vẫn là ENUM nghiêm ngặt, sử dụng ENUM mặc định
                enum_fallback = 'Chờ xử lý'
                if db_status in ['DaGiao', 'Hoàn thành', 'Đã Giao']:
                    enum_fallback = 'DaGiao'
                elif db_status in ['DangGiao', 'Đang Giao']:
                    enum_fallback = 'DangGiao'
                elif db_status in ['DangXuLy', 'Đang Xử Lý']:
                    enum_fallback = 'DangXuLy'
                elif db_status in ['DaHuy', 'Đã Hủy']:
                    enum_fallback = 'DaHuy'
                
                cursor.execute("UPDATE DonHang SET TrangThai = %s WHERE MaDH = %s", (enum_fallback, id))
                mysql.connection.commit()
                flash("Trạng thái đơn hàng đã được cập nhật thành công!", "success")
            except Exception as ex_inner:
                flash(f"Lỗi cập nhật trạng thái: {str(ex_inner)}", "danger")
        finally:
            cursor.close()
        
        return redirect(url_for('donhang'))

    return render_template('admin/update_trangthai.html', don_hang=don_hang)

# Route cho trang xem chi tiết đơn hàng
@app.route('/order_detail/<int:id>', endpoint='order_detail')
@app.route('/order_detail/<int:order_id>', endpoint='order_detail_by_order_id')
@app.route('/order_detail', endpoint='order_detail_query')
def order_detail(id=None, order_id=None):
    if id is None:
        id = order_id or request.args.get('order_id') or request.args.get('id') or request.args.get('ma_dh')
    cursor = mysql.connection.cursor()
    try:
        query_order = """
            SELECT MaDH, HoTen, Email, SDT, DiaChi, NgayDatHang, PhuongThucThanhToan, TrangThai, TongTien
            FROM DonHang
            WHERE MaDH = %s
        """
        cursor.execute(query_order, (id,))
        order = cursor.fetchone()

        if not order:
            flash("Không tìm thấy đơn hàng.", "warning")
            return redirect(url_for('donhang'))

        query_details = """
            SELECT c.MaSP, s.TenSP, c.SoLuong, c.DonGia, c.Size, s.AnhSP
            FROM ChiTietDonHang c
            JOIN SanPham s ON c.MaSP = s.MaSP
            WHERE c.MaDH = %s
        """
        cursor.execute(query_details, (id,))
        order_details = cursor.fetchall()
    finally:
        cursor.close()

    return render_template('admin/order_detail.html', order=order, order_details=order_details, order_detail=order_details)

# Route cho trang xóa đơn hàng
@app.route('/delete_donhang/<int:id>', methods=['GET', 'POST'])
@app.route('/donhang/delete/<int:id>', methods=['GET', 'POST'])
def delete_donhang(id):
    cursor = mysql.connection.cursor()
    try:
        cursor.execute("DELETE FROM DonHang WHERE MaDH = %s", (id,))
        mysql.connection.commit()
        flash("Đơn hàng đã được xóa thành công!", 'success')
    except Exception as e:
        mysql.connection.rollback()
        flash("Đã xảy ra lỗi khi xóa đơn hàng.", 'danger')
        print(f"Lỗi xóa đơn hàng: {e}")
    finally:
        cursor.close()

    return redirect(url_for('donhang'))


#============================== Thong ke ======================================#
@app.route('/thongke')
def thongke():
    cursor = mysql.connection.cursor()

    # Truy vấn tổng số đơn hàng
    cursor.execute("SELECT COUNT(*) AS total_orders FROM DonHang")
    res_orders = cursor.fetchone()
    total_orders = res_orders['total_orders'] if res_orders else 0

    # Truy vấn số đơn hàng đang chờ xử lý
    cursor.execute("SELECT COUNT(*) AS waiting_orders FROM DonHang WHERE TrangThai LIKE '%Chờ%'")
    res_waiting = cursor.fetchone()
    waiting_orders = res_waiting['waiting_orders'] if res_waiting else 0

    # Truy vấn tổng doanh thu
    cursor.execute("SELECT IFNULL(SUM(TongTien), 0) AS total_revenue FROM DonHang")
    res_revenue = cursor.fetchone()
    total_revenue = res_revenue['total_revenue'] if res_revenue else 0

    # Truy vấn tổng số sản phẩm
    cursor.execute("SELECT COUNT(*) AS total_products FROM SanPham")
    res_products = cursor.fetchone()
    total_products = res_products['total_products'] if res_products else 0

    # Truy vấn tổng số người dùng trong hệ thống
    cursor.execute("SELECT COUNT(*) AS total_users FROM TaiKhoan")
    res_users = cursor.fetchone()
    total_users = res_users['total_users'] if res_users else 0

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

    cursor.close()

    months = [str(i) for i in range(1, 13)]
    revenue = [revenue_data.get(i, 0) for i in range(1, 13)]
    quantities = [sales_data.get(i, 0) for i in range(1, 13)]

    return render_template(
        'admin/thongke.html', 
        tong_doanh_thu=total_revenue,
        tong_don_hang=total_orders,
        tong_san_pham=total_products,
        tong_tai_khoan=total_users,
        total_orders=total_orders, 
        waiting_orders=waiting_orders, 
        total_revenue=total_revenue, 
        total_products=total_products,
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
            session['email'] = account['Email']
            session['avatar'] = account.get('AnhDaiDien') or 'avatar/default_avatar.png'
            session['tenkh'] = account.get('HoTen') or account.get('Username')
            session['sdt'] = account.get('SDT') or ''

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
        hoten = request.form.get('hoten', '').strip() or request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        sdt = request.form.get('sdt', '').strip()
        cauhoibaomat = request.form.get('cauhoibaomat', '').strip()
        cautraloibaomat = request.form.get('cautraloibaomat', '').strip()

        if password != confirm_password:
            flash("Mật khẩu xác nhận không khớp!", "error")
            return render_template('admin/dangky.html')

        if not cauhoibaomat or not cautraloibaomat:
            flash("Vui lòng chọn câu hỏi bảo mật và nhập câu trả lời!", "error")
            return render_template('admin/dangky.html')

        cursor = mysql.connection.cursor()
        
        # Kiểm tra trùng lặp Email đã được đăng ký trước đó chưa
        cursor.execute("SELECT MaTaiKhoan FROM TaiKhoan WHERE Email = %s", [email])
        existing_user = cursor.fetchone()
        if existing_user:
            cursor.close()
            flash("Địa chỉ Email này đã được đăng ký trước đó! Vui lòng chọn Email khác hoặc Đăng nhập.", "error")
            return render_template('admin/dangky.html')

        try:
            username_val = email  # Đăng nhập mặc định dùng Email
            cursor.execute("""
                INSERT INTO TaiKhoan (HoTen, Username, Password, Email, CCCD, SDT, DiaChi, CauHoiBaoMat, CauTraLoiBaoMat, MaVaiTro)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                hoten, username_val, password, email, 
                '', sdt, '', cauhoibaomat, cautraloibaomat, 2
            ))
            mysql.connection.commit()
            cursor.close()
            flash("Đăng ký tài khoản thành công! Bạn có thể đăng nhập ngay bây giờ.", "register_success")
            return redirect(url_for('dangnhap'))
        except Exception as e:
            mysql.connection.rollback()
            cursor.close()
            flash("Có lỗi xảy ra trong quá trình đăng ký. Vui lòng thử lại sau!", "error")
            print("Lỗi đăng ký:", e)

    return render_template('admin/dangky.html')

# Route lấy câu hỏi bảo mật cho Quên mật khẩu
@app.route('/get_security_question', methods=['POST'])
def get_security_question():
    data = request.json or {}
    email = data.get('email', '').strip()

    if not email:
        return jsonify({'status': 'error', 'message': 'Vui lòng nhập địa chỉ Email!'}), 400

    cursor = mysql.connection.cursor()
    cursor.execute("SELECT Email, CauHoiBaoMat FROM TaiKhoan WHERE Email = %s", [email])
    account = cursor.fetchone()
    cursor.close()

    if account:
        question = account.get('CauHoiBaoMat') or 'Tên con vật nuôi đầu tiên của bạn?'
        return jsonify({'status': 'success', 'email': account['Email'], 'question': question})
    else:
        return jsonify({'status': 'error', 'message': 'Địa chỉ Email này không tồn tại trong hệ thống!'}), 404

# Route đổi mật khẩu qua Câu hỏi bảo mật
@app.route('/reset_password_security', methods=['POST'])
def reset_password_security():
    data = request.json or {}
    email = data.get('email', '').strip()
    answer = data.get('answer', '').strip()
    new_password = data.get('new_password', '').strip()
    confirm_password = data.get('confirm_password', '').strip()

    if not email or not answer or not new_password:
        return jsonify({'status': 'error', 'message': 'Vui lòng nhập đầy đủ thông tin!'}), 400

    if new_password != confirm_password:
        return jsonify({'status': 'error', 'message': 'Mật khẩu xác nhận không trùng khớp!'}), 400

    if len(new_password) < 6:
        return jsonify({'status': 'error', 'message': 'Mật khẩu phải có ít nhất 6 ký tự!'}), 400

    cursor = mysql.connection.cursor()
    cursor.execute("SELECT MaTaiKhoan, CauTraLoiBaoMat FROM TaiKhoan WHERE Email = %s", [email])
    account = cursor.fetchone()

    if not account:
        cursor.close()
        return jsonify({'status': 'error', 'message': 'Không tìm thấy tài khoản!'}), 404

    db_answer = (account.get('CauTraLoiBaoMat') or '').strip().lower()
    user_answer = answer.strip().lower()

    if db_answer != user_answer:
        cursor.close()
        return jsonify({'status': 'error', 'message': 'Câu trả lời bảo mật không chính xác! Vui lòng thử lại.'}), 400

    try:
        cursor.execute("UPDATE TaiKhoan SET Password = %s WHERE Email = %s", (new_password, email))
        mysql.connection.commit()
        cursor.close()
        return jsonify({'status': 'success', 'message': 'Đổi mật khẩu thành công! Bạn có thể đăng nhập bằng mật khẩu mới.'})
    except Exception as e:
        mysql.connection.rollback()
        cursor.close()
        return jsonify({'status': 'error', 'message': f'Lỗi hệ thống: {str(e)}'}), 500

#Route đăng xuất 
@app.route('/dangxuat')
def dangxuat():
    # Xóa sạch giỏ hàng và thông tin đăng nhập khỏi session khi đăng xuất
    session.pop('loggedin', None)
    session.pop('id', None)
    session.pop('username', None)
    session.pop('role', None)
    session.pop('email', None)
    session.pop('tenkh', None)
    session.pop('sdt', None)
    session.pop('avatar', None)
    session.pop('cart', None)  # Xóa sạch giỏ hàng khi đăng xuất
    flash('Bạn đã đăng xuất tài khoản thành công.', 'logout_success')

    # Chuyển hướng người dùng về trang đăng nhập
    return redirect(url_for('dangnhap'))

#============================== User ==========================================#
# Route cho trang danh mục tronng trang chủ
@app.route('/trangchu', methods=['GET', 'POST'])
def trangchu():
    cursor = mysql.connection.cursor()
    
    # Khởi tạo các biến danh sách sản phẩm và danh mục
    san_pham = []
    danh_muc = []
    search_keyword = ''
    sort_order = ''
    selected_danhmuc_id = request.args.get('danhmuc_id')  # Lấy ID danh mục từ URL

    # Lấy tất cả danh mục loại sản phẩm
    cursor.execute("SELECT * FROM LoaiSanPham")
    danh_muc = cursor.fetchall()

    # Truy vấn lấy danh sách sản phẩm
    query_sanpham = "SELECT * FROM SanPham WHERE 1=1"
    params = []

    # Xử lý tìm kiếm sản phẩm theo tên
    if request.method == 'POST':
        search_keyword = request.form.get('search', '').strip()
        if search_keyword:
            query_sanpham += " AND TenSP LIKE %s"
            params.append(f"%{search_keyword}%")
    else:
        query_sanpham += " AND TenSP LIKE %s"
        params.append("%")

    # Xử lý lọc theo danh mục sản phẩm đã chọn
    if selected_danhmuc_id:
        query_sanpham += " AND MaLoai = %s"
        params.append(selected_danhmuc_id)

    # Xử lý sắp xếp danh sách sản phẩm
    sort_order = request.form.get('sortOrder', '').strip() if request.method == 'POST' else ''
    if sort_order == 'az':
        query_sanpham += " ORDER BY TenSP ASC"
    elif sort_order == 'za':
        query_sanpham += " ORDER BY TenSP DESC"
    elif sort_order == 'price-asc':
        query_sanpham += " ORDER BY Gia ASC"
    elif sort_order == 'price-desc':
        query_sanpham += " ORDER BY Gia DESC"

    # Thực thi truy vấn lấy danh sách sản phẩm
    cursor.execute(query_sanpham, tuple(params))
    san_pham = cursor.fetchall()

    cursor.close()

    # Chuyển hướng và hiển thị giao diện trang chủ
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
        flash('Vui lòng đăng nhập để thêm sản phẩm vào giỏ hàng!', 'login_required')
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
        if str(item['masp']) == str(masp) and str(item.get('size', '40')).strip().lower() == str(size).strip().lower():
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
    session.modified = True
    return jsonify({'status': 'success', 'cart': cart, 'cart_count': len(cart)})

# Route Mua Ngay (yêu cầu đăng nhập & chuyển hướng đến thanh toán)
@app.route('/buy_now', methods=['POST'])
def buy_now():
    if not session.get('loggedin'):
        flash('Vui lòng đăng nhập để mua hàng ngay!', 'login_required')
        return jsonify({
            'status': 'login_required',
            'message': 'Vui lòng đăng nhập để mua hàng ngay!',
            'redirect': url_for('dangnhap')
        })

    masp = request.form.get('masp')
    tensp = request.form.get('tensp')
    gia = request.form.get('gia')
    anhsp = request.form.get('anhsp')
    size = request.form.get('size', '40').strip()
    try:
        soluong = int(request.form.get('soluong', 1))
    except (ValueError, TypeError):
        soluong = 1

    try:
        gia_int = int(float(gia))
    except (ValueError, TypeError):
        return jsonify({'status': 'error', 'message': "Giá sản phẩm không hợp lệ"}), 400

    cart = session.get('cart', [])
    product_exists = False
    for item in cart:
        if str(item['masp']) == str(masp) and str(item.get('size', '40')).strip().lower() == str(size).strip().lower():
            product_exists = True
            item['soluong'] += soluong
            break

    if not product_exists:
        cart.append({
            'masp': masp,
            'tensp': tensp,
            'gia': gia_int,
            'anhsp': anhsp,
            'soluong': soluong,
            'size': size
        })

    session['cart'] = cart
    session.modified = True
    return jsonify({
        'status': 'success',
        'redirect': url_for('checkout')
    })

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

# Route xem lại đơn hàng đã đặt
@app.route('/lsdonhang')
def lsdonhang():
    # Kiểm tra xem người dùng đã đăng nhập chưa
    if 'loggedin' not in session:
        flash("Vui lòng đăng nhập để xem lịch sử đơn hàng.", "warning")
        return redirect(url_for('dangnhap'))
    
    # Lấy email của người dùng đang đăng nhập từ session
    user_email = session.get('email')
    
    if not user_email:
        flash("Không tìm thấy thông tin tài khoản trong phiên làm việc.", "danger")
        return redirect(url_for('dangnhap'))

    cursor = mysql.connection.cursor()
    
    # Nếu là Admin hiển thị tất cả đơn hàng, nếu là User hiển thị theo Email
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


# Route đổi Ảnh đại diện người dùng (User Avatar)
@app.route('/update_avatar', methods=['POST'])
def update_avatar():
    if not session.get('loggedin'):
        flash("Vui lòng đăng nhập để thực hiện thay đổi ảnh đại diện!", "danger")
        return redirect(url_for('dangnhap'))

    if 'avatar' not in request.files:
        flash("Vui lòng chọn tệp ảnh đại diện!", "warning")
        return redirect(request.referrer or url_for('trangchu'))

    file = request.files['avatar']
    if file.filename == '':
        flash("Vui lòng chọn tệp ảnh đại diện!", "warning")
        return redirect(request.referrer or url_for('trangchu'))

    if file:
        filename = secure_filename(file.filename)
        ext = os.path.splitext(filename)[1].lower()
        if ext not in ['.jpg', '.jpeg', '.png', '.webp', '.gif']:
            flash("Định dạng tệp không hợp lệ! Vui lòng chọn ảnh (.jpg, .png, .webp).", "danger")
            return redirect(request.referrer or url_for('trangchu'))

        user_id = session.get('id')
        filename_only = f"avatar_user_{user_id}{ext}"
        new_filename = f"avatar/{filename_only}"
        save_path = os.path.join(app.root_path, 'static', 'img', 'avatar', filename_only)
        file.save(save_path)

        cursor = mysql.connection.cursor()
        try:
            import time
            cursor.execute("UPDATE TaiKhoan SET AnhDaiDien = %s WHERE MaTaiKhoan = %s", (new_filename, user_id))
            mysql.connection.commit()
            session['avatar'] = new_filename
            session['avatar_v'] = int(time.time())
            flash("Cập nhật ảnh đại diện thành công!", "success")
        except Exception as e:
            mysql.connection.rollback()
            flash(f"Lỗi cập nhật ảnh đại diện: {str(e)}", "danger")
        finally:
            cursor.close()

    return redirect(request.referrer or url_for('trangchu'))


if __name__ == '__main__':
    app.run(debug=True)

