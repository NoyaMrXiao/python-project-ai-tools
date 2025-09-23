"""
文件处理工具
"""
import os
from werkzeug.utils import secure_filename
from typing import Set


def allowed_file(filename: str, allowed_extensions: Set[str]) -> bool:
    """检查文件扩展名是否允许"""
    return '.' in filename and \
           get_file_extension(filename).lower() in allowed_extensions


def get_file_extension(filename: str) -> str:
    """获取文件扩展名"""
    return os.path.splitext(filename)[1][1:]


def secure_filename_custom(filename: str) -> str:
    """安全的文件名处理"""
    return secure_filename(filename)
