"""
SD-Turbo 文生图/图生图 API
"""
import base64
from io import BytesIO
from typing import Optional

from PIL import Image
from flask import request, jsonify

from . import api_bp
from ..services.sd_turbo_service import SDTurboService
from ..utils.response_utils import success_response, error_response


_service = SDTurboService()


@api_bp.route('/text-to-image', methods=['POST'])
def sd_turbo_text_to_image():
    try:
        data = request.get_json(force=True) or {}
        prompt: str = data.get('prompt')
        width: Optional[int] = data.get('width', 512)
        height: Optional[int] = data.get('height', 512)
        steps: Optional[int] = data.get('num_inference_steps', 1)
        guidance_scale: Optional[float] = data.get('guidance_scale', 0.0)
        seed: Optional[int] = data.get('seed')

        result = _service.text_to_image(
            prompt=prompt,
            width=width,
            height=height,
            num_inference_steps=steps,
            guidance_scale=guidance_scale,
            seed=seed,
        )
        if result.get('success'):
            return jsonify(success_response(result))
        return jsonify(error_response(result.get('error', '生成失败'))), 400
    except Exception as e:
        return jsonify(error_response(str(e))), 500


@api_bp.route('/image-to-image', methods=['POST'])
def sd_turbo_image_to_image():
    try:
        # 支持 multipart/form-data 上传文件或 JSON base64 输入
        if request.content_type and request.content_type.startswith('multipart/form-data'):
            prompt = request.form.get('prompt')
            width = int(request.form.get('width', 512))
            height = int(request.form.get('height', 512))
            steps = int(request.form.get('num_inference_steps', 2))
            strength = float(request.form.get('strength', 0.5))
            guidance_scale = float(request.form.get('guidance_scale', 0.0))
            seed = request.form.get('seed')
            seed = int(seed) if seed is not None else None

            file = request.files.get('image')
            if not file:
                return jsonify(error_response('缺少 image 文件')), 400
            init_image = Image.open(file.stream).convert('RGB')
        else:
            data = request.get_json(force=True) or {}
            prompt = data.get('prompt')
            width = int(data.get('width', 512))
            height = int(data.get('height', 512))
            steps = int(data.get('num_inference_steps', 2))
            strength = float(data.get('strength', 0.5))
            guidance_scale = float(data.get('guidance_scale', 0.0))
            seed = data.get('seed')
            seed = int(seed) if seed is not None else None

            # data:image/png;base64,... or plain base64
            b64 = data.get('image')
            if not b64:
                return jsonify(error_response('缺少 image(base64) 字段')), 400
            if ',' in b64:
                b64 = b64.split(',', 1)[1]
            img_bytes = base64.b64decode(b64)
            init_image = Image.open(BytesIO(img_bytes)).convert('RGB')

        result = _service.image_to_image(
            prompt=prompt,
            init_image=init_image,
            width=width,
            height=height,
            num_inference_steps=steps,
            strength=strength,
            guidance_scale=guidance_scale,
            seed=seed,
        )
        if result.get('success'):
            return jsonify(success_response(result))
        return jsonify(error_response(result.get('error', '生成失败'))), 400
    except Exception as e:
        return jsonify(error_response(str(e))), 500


