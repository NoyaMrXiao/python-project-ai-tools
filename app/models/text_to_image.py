"""
文本生成图片模型
"""
import torch
from diffusers import AutoPipelineForText2Image
from PIL import Image
from typing import Dict, Any


class TextToImageModel:
    """文本生成图片模型类"""
    
    def __init__(self, model_name: str = "runwayml/stable-diffusion-v1-5"):
        self.model_name = model_name
        self.pipe = None
        self._loaded = False
    
    def load(self):
        """加载模型"""
        if not self._loaded:
            try:
                # 选择设备
                if torch.cuda.is_available():
                    device = "cuda"
                    torch_dtype = torch.float16
                elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
                    device = "mps"
                    torch_dtype = torch.float16
                else:
                    device = "cpu"
                    torch_dtype = torch.float32
                
                self.pipe = AutoPipelineForText2Image.from_pretrained(
                    self.model_name,
                    torch_dtype=torch_dtype,
                    variant="fp16" if torch_dtype == torch.float16 else None
                )
                self.pipe.to(device)
                self._loaded = True
                
            except Exception as e:
                raise Exception(f"加载模型失败: {str(e)}")
    
    def generate_image(self, prompt: str, style: str = "realistic", quality: str = "standard") -> Image.Image:
        """生成图片"""
        if not self._loaded:
            self.load()
        
        # 根据质量和风格调整参数
        if quality == "high":
            num_inference_steps = 50
            guidance_scale = 7.5
        elif quality == "ultra":
            num_inference_steps = 100
            guidance_scale = 7.5
        else:  # standard
            num_inference_steps = 20
            guidance_scale = 7.5
        
        # 根据风格调整提示词
        style_prompts = {
            "realistic": "",
            "anime": ", anime style, manga",
            "oil_painting": ", oil painting style",
            "watercolor": ", watercolor painting",
            "digital_art": ", digital art, concept art",
            "sketch": ", pencil sketch, line art"
        }
        
        enhanced_prompt = prompt + style_prompts.get(style, "")
        
        # 生成图片
        image = self.pipe(
            prompt=enhanced_prompt,
            num_inference_steps=num_inference_steps,
            guidance_scale=guidance_scale,
            width=512,
            height=512
        ).images[0]
        
        return image