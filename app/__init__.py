"""
AI工具集应用工厂
"""
import os
from flask import Flask
from .config import config


def create_app(config_name: str = None) -> Flask:
    """应用工厂函数"""
    app = Flask(__name__)
    
    # 获取配置
    config_name = config_name or os.environ.get('FLASK_ENV', 'default')
    app.config.from_object(config[config_name])
    
    # 初始化配置
    config[config_name].init_app(app)
    
    # 注册蓝图
    from .api import api_bp
    from .views import main_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp)
    
    return app
