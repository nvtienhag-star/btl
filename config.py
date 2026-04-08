# config.py
import mysql.connector
from mysql.connector import Error

# =====================================================
# CẤU HÌNH DATABASE - THAY ĐỔI THEO MÁY CỦA BẠN
# =====================================================
DB_CONFIG = {
    'host': 'localhost',        # Địa chỉ MySQL (thường là localhost)
    'port': 3306,               # Cổng MySQL (mặc định 3306)
    'user': 'root',             # Tên đăng nhập MySQL
    'password': '123456',             # Mật khẩu MySQL (để trống nếu không có)
    'database': 'internship_management',  # Tên database
    'charset': 'utf8mb4',
    'autocommit': True          # Tự động commit
}

def get_db_connection():
    """Lấy kết nối đến database"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        print(f"Lỗi kết nối database: {e}")
        return None

def test_connection():
    """Kiểm tra kết nối database"""
    conn = get_db_connection()
    if conn:
        print("✓ Kết nối database thành công!")
        conn.close()
        return True
    else:
        print("✗ Kết nối database thất bại!")
        return False

# Nếu chạy trực tiếp file này để test
if __name__ == '__main__':
    test_connection()