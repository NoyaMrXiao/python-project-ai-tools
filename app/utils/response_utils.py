"""
响应工具
"""
from typing import Dict, Any, Optional
from flask import jsonify


def success_response(data: Optional[Dict[str, Any]] = None, message: str = "操作成功") -> Dict[str, Any]:
    """成功响应"""
    response = {
        'success': True,
        'message': message
    }
    if data:
        response.update(data)
    return response


def error_response(message: str = "操作失败", error_code: int = 400, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """错误响应"""
    response = {
        'success': False,
        'error': message,
        'error_code': error_code
    }
    if data:
        response.update(data)
    return response
