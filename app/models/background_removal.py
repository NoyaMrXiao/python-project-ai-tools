"""
背景移除模型管理
"""
import torch
from transformers import pipeline
from typing import Dict, Any, Optional
from PIL import Image
import warnings

# 忽略图像处理器警告
warnings.filterwarnings("ignore", message=".*slow image processor.*")
warnings.filterwarnings("ignore", message=".*use_fast.*")


class BackgroundRemovalModel:
    """背景移除模型类"""
    
    def __init__(self, model_name: str = "briaai/RMBG-1.4"):
        self.model_name = model_name
        self.pipe = None
        self.device_info = None
        self.model_info = None
        self._loaded = False
    
    def load(self) -> None:
        """加载模型"""
        if self._loaded:
            return
            
        print(f"正在加载背景移除模型: {self.model_name}")
        try:
            # 尝试使用本地缓存的模型
            self.pipe = pipeline(
                "image-segmentation", 
                model=self.model_name, 
                trust_remote_code=True, 
                local_files_only=True,
                use_fast=True  # 使用快速图像处理器
            )
            print("使用本地缓存的模型")
        except:
            print("本地模型不存在，尝试在线下载...")
            try:
                self.pipe = pipeline(
                    "image-segmentation", 
                    model=self.model_name, 
                    trust_remote_code=True,
                    use_fast=True  # 使用快速图像处理器
                )
                print("模型下载成功")
            except Exception as e:
                print(f"模型加载失败: {e}")
                raise e
        
        # 获取设备信息
        self.device_info = self._get_device_info()
        self.model_info = self._get_model_info()
        self._loaded = True
    
    def process_image(self, image: Image.Image) -> Image.Image:
        """处理图片，移除背景"""
        if not self._loaded:
            self.load()
        
        # 如果是RGBA模式，转换为RGB
        if image.mode == 'RGBA':
            image = image.convert('RGB')
        
        # 处理图片
        print("正在处理图片...")
        result_image = self.pipe(image)
        
        return result_image
    
    def _get_device_info(self) -> Dict[str, Any]:
        """获取设备信息"""
        device_info = {
            'device': str(torch.cuda.get_device_name(0)) if torch.cuda.is_available() else 'CPU',
            'device_type': 'CUDA' if torch.cuda.is_available() else 'CPU',
            'cuda_available': torch.cuda.is_available(),
            'mps_available': torch.backends.mps.is_available() if hasattr(torch.backends, 'mps') else False
        }
        
        if torch.cuda.is_available():
            device_info['gpu_name'] = torch.cuda.get_device_name(0)
            device_info['gpu_memory'] = f"{torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB"
        elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
            device_info['gpu_name'] = 'Apple Silicon GPU (MPS)'
            device_info['gpu_memory'] = 'Shared with System'
        else:
            device_info['gpu_name'] = 'CPU'
            device_info['gpu_memory'] = 'N/A'
        
        return device_info
    
    def _get_model_info(self) -> Dict[str, str]:
        """获取模型信息"""
        return {
            'model_name': 'RMBG-1.4',
            'model_author': 'BriaAI',
            'model_type': 'Image Segmentation',
            'model_description': 'High-quality background removal model'
        }
    
    def get_system_info(self) -> Dict[str, Any]:
        """获取系统信息"""
        if not self._loaded:
            self.load()
        
        return {
            'device_info': self.device_info,
            'model_info': self.model_info
        }
