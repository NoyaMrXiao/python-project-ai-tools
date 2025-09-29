"""
文本生成图片服务
"""
import io
import base64
from typing import Dict, Any
from ..models.text_to_image import TextToImageModel
from ..config import Config


class TextToImageService:
    """文本生成图片服务类"""
    
    def __init__(self):
        self.models = {}  # 缓存不同模型的实例
    
    def get_model(self, model_name: str) -> TextToImageModel:
        """获取或创建模型实例"""
        if model_name not in self.models:
            self.models[model_name] = TextToImageModel(model_name)
        return self.models[model_name]
    
    def get_default_model_name(self) -> str:
        """获取默认模型名称（来自配置）"""
        return getattr(Config, 'TEXT_TO_IMAGE_MODEL_NAME', 'runwayml/stable-diffusion-v1-5')
    
    def is_model_loaded(self, model_name: str) -> bool:
        """检查模型是否已加载"""
        model = self.models.get(model_name)
        return bool(model and getattr(model, "_loaded", False))
    
    def get_loaded_models(self) -> Dict[str, bool]:
        """返回已知模型及其加载状态"""
        return {name: getattr(model, "_loaded", False) for name, model in self.models.items()}
    
    def preload_model(self, model_name: str) -> Dict[str, Any]:
        """预加载指定模型（阻塞直到完成）"""
        try:
            model = self.get_model(model_name)
            model.load()
            return {"success": True, "model": model_name, "loaded": getattr(model, "_loaded", False), "fallback": False}
        except Exception as e:
            # 尝试回退至默认模型
            default_name = self.get_default_model_name()
            if model_name != default_name:
                try:
                    default_model = self.get_model(default_name)
                    default_model.load()
                    return {"success": True, "model": default_name, "loaded": getattr(default_model, "_loaded", False), "fallback": True, "error": str(e)}
                except Exception as e2:
                    return {"success": False, "error": f"primary: {e}; fallback: {e2}", "model": model_name}
            return {"success": False, "error": str(e), "model": model_name}
    
    def generate_image(self, prompt: str, style: str = "realistic", quality: str = "standard", model_name: str = "runwayml/stable-diffusion-v1-5") -> Dict[str, Any]:
        """生成图片"""
        try:
            if not prompt.strip():
                return {
                    'success': False,
                    'error': '请输入图片描述'
                }
            
            # 获取指定的模型
            model = self.get_model(model_name)
            
            # 生成图片
            try:
                image = model.generate_image(prompt, style, quality)
                used_model_name = model_name
                fallback_used = False
            except Exception as gen_err:
                # 回退到默认模型
                default_name = self.get_default_model_name()
                if model_name != default_name:
                    try:
                        default_model = self.get_model(default_name)
                        image = default_model.generate_image(prompt, style, quality)
                        used_model_name = default_name
                        fallback_used = True
                    except Exception as gen_err_fb:
                        return {
                            'success': False,
                            'error': f'生成失败: primary={gen_err}; fallback={gen_err_fb}'
                        }
                else:
                    return {
                        'success': False,
                        'error': f'生成失败: {gen_err}'
                    }
            
            # 将图片转换为base64
            output_buffer = io.BytesIO()
            image.save(output_buffer, format='PNG')
            output_buffer.seek(0)
            
            img_base64 = base64.b64encode(output_buffer.getvalue()).decode('utf-8')
            
            return {
                'success': True,
                'image': f'data:image/png;base64,{img_base64}',
                'model_used': used_model_name,
                'fallback': fallback_used
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'生成图片时出错: {str(e)}'
            }
