"""
API模块
"""
from flask import Blueprint

# 创建API蓝图
api_bp = Blueprint('api', __name__, url_prefix='/api')

# 导入路由
from . import background_removal, text_to_image, text_to_audio, system
from . import sd_turbo
