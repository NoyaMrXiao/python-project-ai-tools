"""
背景移除API路由
"""
from flask import request, jsonify
from werkzeug.utils import secure_filename
from PIL import Image
from ..services.background_removal_service import BackgroundRemovalService
from ..utils.file_utils import allowed_file
from ..utils.response_utils import success_response, error_response
from . import api_bp


@api_bp.route('/upload', methods=['POST'])
def upload_file():
    """处理图片上传和背景移除"""
    try:
        if 'file' not in request.files:
            return jsonify(error_response('没有选择文件')), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify(error_response('没有选择文件')), 400
        
        if file:
            # 检查文件类型
            if not allowed_file(file.filename, {'png', 'jpg', 'jpeg', 'gif', 'webp'}):
                return jsonify(error_response('不支持的文件格式')), 400
            
            # 读取图片
            image = Image.open(file.stream)
            
            # 创建服务实例并处理图片
            service = BackgroundRemovalService()
            result = service.process_image(image)
            
            if result['success']:
                return jsonify(success_response(result))
            else:
                return jsonify(error_response(result['error'])), 500
                
    except Exception as e:
        print(f"处理图片时出错: {e}")
        return jsonify(error_response(f'处理图片时出错: {str(e)}')), 500
