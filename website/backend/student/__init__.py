# website/backend/student/__init__.py
from flask import Blueprint

# Tạo Blueprint
student_bp = Blueprint('student_bp', __name__, url_prefix='/student')

# Import các route SAU KHI đã tạo blueprint
# Dùng import tuyệt đối để tránh vòng tròn
from website.backend.student import dashboard
from website.backend.student import profile
from website.backend.student import period
from website.backend.student import position
from website.backend.student import registration
from website.backend.student import report
from website.backend.student import result
from website.backend.student import feedback
from website.backend.student import schedule
from website.backend.student import document