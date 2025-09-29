"""
文本生成图片API路由
"""
from flask import request, jsonify
from ..services.text_to_image_service import TextToImageService
from ..utils.response_utils import success_response, error_response
from ..utils.huggingface_models_finder import HuggingFaceModelFinder
from . import api_bp


# 共享的服务实例（避免重复加载）
_text2img_service = TextToImageService()


@api_bp.route('/generate-image', methods=['POST'])
def generate_image():
    """文本生成图片API"""
    try:
        data = request.get_json()
        prompt = data.get('prompt', '')
        style = data.get('style', 'realistic')
        quality = data.get('quality', 'standard')
        model_name = data.get('model', 'runwayml/stable-diffusion-v1-5')
        
        if not prompt:
            return jsonify(error_response('请输入图片描述')), 400
        
        # 创建服务实例并生成图片
        result = _text2img_service.generate_image(prompt, style, quality, model_name)
        
        if result['success']:
            return jsonify(success_response(result))
        else:
            return jsonify(error_response(result['error'])), 500
            
    except Exception as e:
        print(f"生成图片时出错: {e}")
        return jsonify(error_response(f'生成图片时出错: {str(e)}')), 500


@api_bp.route('/models/text-to-image', methods=['GET'])
def get_text_to_image_models():
    """获取可用的文本生成图片模型列表"""
    try:
        finder = HuggingFaceModelFinder()
        
        # 获取参数
        limit = request.args.get('limit', 10, type=int)
        min_downloads = request.args.get('min_downloads', 1000, type=int)
        
        # 搜索模型
        models = finder.search_models_by_category(
            category='text-to-image',
            limit=limit,
            min_downloads=min_downloads
        )
        
        # 格式化返回数据
        formatted_models = []
        for model in models:
            formatted_models.append({
                'id': model['id'],
                'name': model['id'].split('/')[-1],  # 提取模型名称
                'downloads': model['downloads'],
                'likes': model['likes'],
                'tags': model['tags'][:5],  # 只返回前5个标签
                'library_name': model['library_name'],
                'safetensors': model['safetensors'],
                'gated': model['gated']
            })
        
        return jsonify(success_response({
            'models': formatted_models,
            'total': len(formatted_models)
        }))
        
    except Exception as e:
        print(f"获取模型列表时出错: {e}")
        return jsonify(error_response(f'获取模型列表时出错: {str(e)}')), 500


@api_bp.route('/models/loaded', methods=['GET'])
def get_loaded_models():
    """返回当前已缓存的模型及其加载状态"""
    try:
        loaded = _text2img_service.get_loaded_models()
        return jsonify(success_response({
            'loaded_models': loaded
        }))
    except Exception as e:
        print(f"获取已加载模型时出错: {e}")
        return jsonify(error_response(f'获取已加载模型时出错: {str(e)}')), 500


@api_bp.route('/models/load', methods=['POST'])
def load_model():
    """预加载指定模型（前端可显示进度文案）"""
    try:
        data = request.get_json(force=True) or {}
        model_name = data.get('model') or data.get('model_name')
        if not model_name:
            return jsonify(error_response('缺少 model 参数')), 400
        result = _text2img_service.preload_model(model_name)
        if result.get('success'):
            return jsonify(success_response(result))
        return jsonify(error_response(result.get('error', '加载失败'))), 500
    except Exception as e:
        print(f"预加载模型时出错: {e}")
        return jsonify(error_response(f'预加载模型时出错: {str(e)}')), 500


@api_bp.route('/models/categories', methods=['GET'])
def get_model_categories():
    """获取支持的模型类别"""
    try:
        finder = HuggingFaceModelFinder()
        categories = finder.get_all_categories()
        
        return jsonify(success_response({
            'categories': categories
        }))
        
    except Exception as e:
        print(f"获取模型类别时出错: {e}")
        return jsonify(error_response(f'获取模型类别时出错: {str(e)}')), 500


@api_bp.route('/models/search', methods=['GET'])
def search_models():
    """搜索模型"""
    try:
        finder = HuggingFaceModelFinder()
        
        # 获取参数
        category = request.args.get('category', 'text-to-image')
        keyword = request.args.get('keyword', '')
        limit = request.args.get('limit', 10, type=int)
        min_downloads = request.args.get('min_downloads', 1000, type=int)
        
        if keyword:
            # 按关键词搜索
            models = finder.search_models_by_keyword(
                keyword=keyword,
                limit=limit,
                min_downloads=min_downloads
            )
        else:
            # 按类别搜索
            models = finder.search_models_by_category(
                category=category,
                limit=limit,
                min_downloads=min_downloads
            )
        
        # 格式化返回数据
        formatted_models = []
        for model in models:
            formatted_models.append({
                'id': model['id'],
                'name': model['id'].split('/')[-1],
                'downloads': model['downloads'],
                'likes': model['likes'],
                'tags': model['tags'][:5],
                'library_name': model['library_name'],
                'pipeline_tag': model['pipeline_tag'],
                'safetensors': model['safetensors'],
                'gated': model['gated']
            })
        
        return jsonify(success_response({
            'models': formatted_models,
            'total': len(formatted_models),
            'category': category,
            'keyword': keyword
        }))
        
    except Exception as e:
        print(f"搜索模型时出错: {e}")
        return jsonify(error_response(f'搜索模型时出错: {str(e)}')), 500
