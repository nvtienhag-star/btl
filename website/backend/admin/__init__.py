from flask import Blueprint

admin_bp = Blueprint('admin_bp', __name__, url_prefix='/admin')

from website.backend.admin import dashboard
from website.backend.admin import system_management
from website.backend.admin import period_management
from website.backend.admin import position_approval
from website.backend.admin import forms_notifications
