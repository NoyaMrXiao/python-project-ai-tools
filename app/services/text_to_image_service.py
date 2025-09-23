"""
文本生成图片服务
"""
import io
import base64
from typing import Dict, Any
from ..models.text_to_image import TextToImageModel


class TextToImageService:
    """文本生成图片服务类"""
    
    def __init__(self):
        self.model = TextToImageModel()
    
    def generate_image(self, prompt: str, style: str = "realistic", quality: str = "standard") -> Dict[str, Any]:
        """生成图片"""
        try:
            if not prompt.strip():
                return {
                    'success': False,
                    'error': '请输入图片描述'
                }
            
            # 生成图片
            image = self.model.generate_image(prompt, style, quality)
            
            # 将图片转换为base64
            output_buffer = io.BytesIO()
            image.save(output_buffer, format='PNG')
            output_buffer.seek(0)
            
            img_base64 = base64.b64encode(output_buffer.getvalue()).decode('utf-8')
            
            return {
                'success': True,
                'image': f'data:image/png;base64,{img_base64}'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'生成图片时出错: {str(e)}'
            }
