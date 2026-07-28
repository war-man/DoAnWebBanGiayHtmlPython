-- =======================================================
-- FILE SEED DATA CHO CƠ SỞ DỮ LIỆU CỬA HÀNG BÁN GIÀY
-- Database Name: QuanLyBanHang
-- =======================================================

CREATE DATABASE IF NOT EXISTS QuanLyBanHang DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE QuanLyBanHang;

-- 1. Bảng VaiTro
DROP TABLE IF EXISTS ChiTietDonHang;
DROP TABLE IF EXISTS DonHang;
DROP TABLE IF EXISTS SanPham;
DROP TABLE IF EXISTS LoaiSanPham;
DROP TABLE IF EXISTS ThuongHieu;
DROP TABLE IF EXISTS OTP;
DROP TABLE IF EXISTS TaiKhoan;
DROP TABLE IF EXISTS VaiTro;

CREATE TABLE VaiTro (
    MaVaiTro INT AUTO_INCREMENT PRIMARY KEY,
    TenVaiTro VARCHAR(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO VaiTro (MaVaiTro, TenVaiTro) VALUES 
(1, 'admin'),
(2, 'user');

-- 2. Bảng TaiKhoan
CREATE TABLE TaiKhoan (
    MaTaiKhoan INT AUTO_INCREMENT PRIMARY KEY,
    HoTen VARCHAR(50) NOT NULL,
    Username VARCHAR(255) NOT NULL UNIQUE,
    Password VARCHAR(255) NOT NULL,
    Email VARCHAR(255) NOT NULL,
    CCCD VARCHAR(100),
    SDT VARCHAR(20),
    DiaChi VARCHAR(255),
    AnhDaiDien VARCHAR(255) DEFAULT 'avatar/default_avatar.png',
    CauHoiBaoMat VARCHAR(255) DEFAULT 'Tên con vật nuôi đầu tiên của bạn?',
    CauTraLoiBaoMat VARCHAR(255) DEFAULT 'cho',
    NgayTao DATETIME DEFAULT CURRENT_TIMESTAMP,
    MaVaiTro INT NOT NULL,
    CONSTRAINT FK_TaiKhoan_VaiTro
        FOREIGN KEY (MaVaiTro) REFERENCES VaiTro(MaVaiTro)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO TaiKhoan (HoTen, Username, Password, Email, CCCD, SDT, DiaChi, AnhDaiDien, CauHoiBaoMat, CauTraLoiBaoMat, MaVaiTro) VALUES 
('Quản Trị Viên', 'admin', 'admin123', 'admin@gmail.com', '123456789012', '0987654321', '266 Đội Cấn, Ba Đình, Hà Nội', 'avatar/default_avatar.png', 'Tên con vật nuôi đầu tiên của bạn?', 'cho', 1),
('Khách Hàng Demo', 'user', 'user123', 'user@gmail.com', '987654321098', '0912345678', '123 Nguyễn Huệ, Quận 1, TP. Hồ Chí Minh', 'avatar/default_avatar.png', 'Tên con vật nuôi đầu tiên của bạn?', 'cho', 2);

-- 3. Bảng OTP
CREATE TABLE OTP (
    MaOTP INT AUTO_INCREMENT PRIMARY KEY,
    OTPCode VARCHAR(6) NOT NULL,
    Email VARCHAR(150) NOT NULL,
    IsVerified BIT DEFAULT 0,
    ExpirationTime DATETIME NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Bảng LoaiSanPham
CREATE TABLE LoaiSanPham (
    MaLoai INT AUTO_INCREMENT PRIMARY KEY,
    TenLoai VARCHAR(100) NOT NULL,
    AnhLoai VARCHAR(255)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO LoaiSanPham (MaLoai, TenLoai, AnhLoai) VALUES 
(1, 'Giày Thể Thao', 'cat_thethao.png'),
(2, 'Giày Running', 'cat_running.png'),
(3, 'Giày Sneaker', 'cat_sneaker.png'),
(4, 'Giày Custom', 'cat_custom.png'),
(5, 'Sandal & Dép', 'cat_sandal.png');

-- 5. Bảng ThuongHieu
CREATE TABLE ThuongHieu (
    MaTH INT AUTO_INCREMENT PRIMARY KEY,
    TenTH VARCHAR(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO ThuongHieu (MaTH, TenTH) VALUES 
(1, 'Nike'),
(2, 'Adidas'),
(3, 'Puma'),
(4, 'Jordan'),
(5, 'Converse'),
(6, 'Vans');

-- 6. Bảng SanPham (Có trường Size)
CREATE TABLE SanPham (
    MaSP INT AUTO_INCREMENT PRIMARY KEY,
    TenSP VARCHAR(100) NOT NULL,
    Gia DECIMAL(12,2) NOT NULL,
    SoLuong INT DEFAULT 0,
    Size VARCHAR(100) DEFAULT '38, 39, 40, 41, 42, 43',
    AnhSP VARCHAR(255) DEFAULT 'product/default_shoe.png',
    MoTa TEXT,
    MaLoai INT NOT NULL,
    MaTH INT NOT NULL,
    CONSTRAINT FK_SanPham_Loai
        FOREIGN KEY (MaLoai) REFERENCES LoaiSanPham(MaLoai),
    CONSTRAINT FK_SanPham_ThuongHieu
        FOREIGN KEY (MaTH) REFERENCES ThuongHieu(MaTH)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO SanPham (MaSP, TenSP, Gia, SoLuong, Size, AnhSP, MoTa, MaLoai, MaTH) VALUES 
(1, 'Nike Air Force 1 \'07 White', 2690000, 50, '38, 39, 40, 41, 42, 43', 'product/nike_af1_white.png', 'Mẫu giày huyền thoại Nike Air Force 1 với chất liệu da cao cấp màu trắng tinh khôi, đệm Air êm ái tôn dáng năng động.', 3, 1),
(2, 'Nike Air Max 270 Black', 3490000, 40, '39, 40, 41, 42, 43, 44', 'product/nike_airmax270_black.png', 'Đệm gót Air Max lớn nhất của Nike mang lại trải nghiệm êm ái tối đa, thân giày dệt kiên cố thoáng khí.', 2, 1),
(3, 'Adidas Ultraboost Light', 3990000, 30, '38, 39, 40, 41, 42, 43', 'product/adidas_ultraboost_light.png', 'Giày chạy bộ đỉnh cao Adidas Ultraboost với hạt Boost siêu nhẹ đàn hồi năng lượng, đế Continental bám chống trượt.', 2, 2),
(4, 'Adidas Forum Low White Blue', 2300000, 35, '37, 38, 39, 40, 41, 42', 'product/adidas_forum_low.png', 'Phong cách bóng rổ retro thập niên 80 với quai quấn cổ điển và chất liệu da bền bỉ.', 3, 2),
(5, 'Air Jordan 1 Retro High Chicago', 4890000, 20, '40, 41, 42, 43, 44', 'product/jordan1_chicago.png', 'Mẫu giày Air Jordan 1 phối màu Chicago kinh điển gắn liền với tên tuổi huyền thoại Michael Jordan.', 1, 4),
(6, 'Air Jordan 4 Cement Grey', 5500000, 15, '39, 40, 41, 42, 43', 'product/jordan4_cement.png', 'Thiết kế Air Jordan 4 với khoen xỏ dây nhựa đặc trưng và hoạ tiết đá xi măng cá tính.', 1, 4),
(7, 'Puma Suede Classic Black', 1850000, 45, '36, 37, 38, 39, 40, 41, 42', 'product/puma_suede_black.png', 'Chất liệu da lộn mịn màng trứ danh của Puma, biểu tượng thời trang đường phố bền vững qua nhiều thập kỷ.', 3, 3),
(8, 'Puma Deviate Nitro Running', 2890000, 25, '39, 40, 41, 42, 43', 'product/puma_deviate_nitro.png', 'Công nghệ đệm Nitro nhẹ như bẫy mây giúp bứt phá tốc độ trên đường chạy marathon.', 2, 3),
(9, 'Converse Chuck Taylor 70s Black High', 1950000, 60, '36, 37, 38, 39, 40, 41, 42, 43', 'product/converse_chuck70_black.png', 'Giày vải Canvas cổ cao Converse 1970s với đế ngà phủ bóng vintage, lót giày êm ái chống mỏi.', 3, 5),
(10, 'Converse Run Star Hike Black', 2450000, 30, '36, 37, 38, 39, 40', 'product/converse_runstar_hike.png', 'Đột phá phong cách với đế xuồng gợn sóng ziczac cá tính, tôn chiều cao và vô cùng nổi bật.', 4, 5),
(11, 'Vans Old Skool Core Classics', 1750000, 50, '36, 37, 38, 39, 40, 41, 42, 43', 'product/vans_oldskool_classic.png', 'Mẫu giày trượt ván biểu tượng với sọc Jazz lượn sóng bên hông da thật và đế tổ ong bám ván.', 3, 6),
(12, 'Vans Knu Skool Bumper Black', 2100000, 25, '37, 38, 39, 40, 41, 42', 'product/vans_knuskool_black.png', 'Cực phẩm phong cách Y2K béo mập 3D, lưỡi gà và cổ giày dầy dặn cho vẻ ngoài độc lạ.', 4, 6),
(13, 'Nike Air Force 1 Off-White Custom', 6200000, 10, '40, 41, 42, 43', 'product/nike_af1_offwhite.png', 'Phiên bản Custom nghệ thuật mang phong cách deconstructive độc đáo và dây thắt khoá cam.', 4, 1),
(14, 'Adidas Adilette Sandal Sport', 950000, 40, '38, 39, 40, 41, 42', 'product/adidas_adilette_sandal.png', 'Dép sandal quai dán Adidas chống nước nhanh khô, đệm lòng chân siêu êm ái cho mùa hè.', 5, 2);

-- 7. Bảng DonHang
CREATE TABLE DonHang (
    MaDH INT AUTO_INCREMENT PRIMARY KEY,
    NgayDatHang DATETIME DEFAULT CURRENT_TIMESTAMP,
    HoTen VARCHAR(255),
    Email VARCHAR(255),
    SDT VARCHAR(20),
    CCCD VARCHAR(20),
    DiaChi VARCHAR(255),
    TongTien DECIMAL(12,2),
    TrangThai ENUM('ChoXacNhan','DangXuLy','DangGiao','DaGiao','DaHuy') DEFAULT 'ChoXacNhan',
    PhuongThucThanhToan VARCHAR(100)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO DonHang (MaDH, NgayDatHang, HoTen, Email, SDT, CCCD, DiaChi, TongTien, TrangThai, PhuongThucThanhToan) VALUES 
(1, NOW(), 'Khách Hàng Demo', 'user@gmail.com', '0912345678', '987654321098', '123 Nguyễn Huệ, Quận 1, TP. Hồ Chí Minh', 4640000, 'DaGiao', 'Thanh toán khi nhận hàng');

-- 8. Bảng ChiTietDonHang (Có trường Size)
CREATE TABLE ChiTietDonHang (
    MaCT INT AUTO_INCREMENT PRIMARY KEY,
    MaDH INT NOT NULL,
    MaSP INT NOT NULL,
    SoLuong INT NOT NULL,
    DonGia DECIMAL(12,2) NOT NULL,
    Size VARCHAR(20) DEFAULT '40',
    CONSTRAINT FK_CTDH_DonHang
        FOREIGN KEY (MaDH) REFERENCES DonHang(MaDH) ON DELETE CASCADE,
    CONSTRAINT FK_CTDH_SanPham
        FOREIGN KEY (MaSP) REFERENCES SanPham(MaSP)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO ChiTietDonHang (MaDH, MaSP, SoLuong, DonGia, Size) VALUES 
(1, 1, 1, 2690000, '41'),
(1, 9, 1, 1950000, '42');
