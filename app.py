# app.py
from flask import Flask, redirect, url_for
from database import call_procedure, call_procedure_list
import os

app = Flask(__name__, template_folder='website/templates', static_folder='website/static')
app.secret_key = 'your-secret-key-here'

# =====================================================
# CẤU HÌNH UPLOAD FILE
# =====================================================
app.config['UPLOAD_FOLDER'] = 'website/static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # Giới hạn 16MB

# Tạo thư mục upload nếu chưa có
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Import và đăng ký blueprint
from website.backend.auth import auth_bp
from website.backend.notifications import notifications_bp
from website.backend.student import student_bp
from website.backend.lecturer import lecturer_bp
from website.backend.admin import admin_bp
from website.backend.company import company_bp

# Đăng ký blueprint
app.register_blueprint(auth_bp)
app.register_blueprint(notifications_bp)
app.register_blueprint(student_bp)
app.register_blueprint(lecturer_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(company_bp)

@app.route('/')
def home():
    return redirect(url_for('auth.index'))

if __name__ == '__main__':
    app.run(debug=True)