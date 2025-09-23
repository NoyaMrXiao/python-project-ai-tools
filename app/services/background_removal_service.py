"""
背景移除服务
"""
import io
import base64
import uuid
from typing import Dict, Any
from PIL import Image
from ..models.background_removal import BackgroundRemovalModel


class BackgroundRemovalService:
    """背景移除服务类"""
    
    def __init__(self):
        self.model = BackgroundRemovalModel()
    
    def process_image(self, image: Image.Image) -> Dict[str, Any]:
        """处理图片，移除背景"""
        try:
            # 处理图片
            result_image = self.model.process_image(image)
            
            # 保存结果到内存
            output_buffer = io.BytesIO()
            result_image.save(output_buffer, format='PNG')
            output_buffer.seek(0)
            
            # 转换为base64用于前端显示
            img_base64 = base64.b64encode(output_buffer.getvalue()).decode('utf-8')
            
            # 生成唯一文件名
            unique_id = str(uuid.uuid4())
            
            return {
                'success': True,
                'image': f'data:image/png;base64,{img_base64}',
                'filename': f'no_background_{unique_id}.png'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'处理图片时出错: {str(e)}'
            }
    
    def get_system_info(self) -> Dict[str, Any]:
        """获取系统信息"""
        try:
            system_info = self.model.get_system_info()
            return {
                'success': True,
                'device_info': system_info['device_info'],
                'model_info': system_info['model_info']
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
