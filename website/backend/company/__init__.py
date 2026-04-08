# website/backend/company/__init__.py
from flask import Blueprint

# Tạo Blueprint
company_bp = Blueprint('company_bp', __name__, url_prefix='/company')

# Import các route SAU KHI đã tạo blueprint
# Dùng import tuyệt đối để tránh vòng tròn
from website.backend.company import dashboard
from website.backend.company import profile
from website.backend.company import position
from website.backend.company import student
from website.backend.company import report
from website.backend.company import result