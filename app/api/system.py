"""
系统信息API路由
"""
from flask import jsonify
from ..services.background_removal_service import BackgroundRemovalService
from ..utils.response_utils import success_response, error_response
from . import api_bp


@api_bp.route('/system-info')
def get_system_info():
    """获取系统信息"""
    try:
        service = BackgroundRemovalService()
        result = service.get_system_info()
        
        if result['success']:
            return jsonify(success_response(result))
        else:
            return jsonify(error_response(result['error'])), 500
            
    except Exception as e:
        return jsonify(error_response(str(e))), 500
