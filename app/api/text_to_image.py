"""
文本生成图片API路由
"""
from flask import request, jsonify
from ..services.text_to_image_service import TextToImageService
from ..utils.response_utils import success_response, error_response
from . import api_bp


@api_bp.route('/generate-image', methods=['POST'])
def generate_image():
    """文本生成图片API"""
    try:
        data = request.get_json()
        prompt = data.get('prompt', '')
        style = data.get('style', 'realistic')
        quality = data.get('quality', 'standard')
        
        if not prompt:
            return jsonify(error_response('请输入图片描述')), 400
        
        # 创建服务实例并生成图片
        service = TextToImageService()
        result = service.generate_image(prompt, style, quality)
        
        if result['success']:
            return jsonify(success_response(result))
        else:
            return jsonify(error_response(result['error'])), 500
            
    except Exception as e:
        print(f"生成图片时出错: {e}")
        return jsonify(error_response(f'生成图片时出错: {str(e)}')), 500
