from flask import Blueprint

# Tạo Blueprint cho giảng viên
lecturer_bp = Blueprint('lecturer_bp', __name__, url_prefix='/lecturer')

# Import các route SAU KHI đã tạo blueprint
from website.backend.lecturer import dashboard
from website.backend.lecturer import profile
from website.backend.lecturer import students
from website.backend.lecturer import registrations
from website.backend.lecturer import reports
from website.backend.lecturer import results
from website.backend.lecturer import documents
