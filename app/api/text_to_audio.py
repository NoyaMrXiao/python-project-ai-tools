"""
文本转语音 API
"""
from flask import request, jsonify
from . import api_bp
from ..services.text_to_audio_service import TextToAudioService
from ..utils.response_utils import success_response, error_response


_tts_service = TextToAudioService()


@api_bp.route('/generate-audio', methods=['POST'])
def generate_audio():
    try:
        data = request.get_json() or {}
        text = data.get('text', '').strip()
        voice = data.get('voice')
        model_name = data.get('model')

        if not text:
            return jsonify(error_response('请输入要合成的文本')), 400

        result = _tts_service.generate_audio(text=text, voice=voice, model_name=model_name)
        if result.get('success'):
            return jsonify(success_response({
                'audio': result.get('audio'),
                'model': result.get('model')
            }))
        return jsonify(error_response(result.get('error', '合成失败'))), 500
    except Exception as e:
        return jsonify(error_response(f'生成音频时出错: {str(e)}')), 500


@api_bp.route('/models/text-to-audio', methods=['GET'])
def get_text_to_audio_models():
    try:
        # 简单返回一个可用模型列表（后续可接入 HuggingFace 发现器）
        return jsonify(success_response({
            'models': [
                {'id': 'facebook/mms-tts-zh', 'name': 'MMS 中文 TTS'},
                {'id': 'microsoft/speecht5_tts', 'name': 'SpeechT5 多语言 TTS'}
            ],
            'default': _tts_service.get_default_model_name()
        }))
    except Exception as e:
        return jsonify(error_response(f'获取模型列表失败: {str(e)}')), 500


