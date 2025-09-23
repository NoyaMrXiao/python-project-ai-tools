"""
文本生成图片模型管理 - 使用 Stable Diffusion 模型
"""
import torch
from diffusers import DiffusionPipeline
from typing import Dict, Any, Optional
from PIL import Image, ImageDraw, ImageFont
import io
import time
import os
import ssl
import urllib3
from huggingface_hub import snapshot_download

# 禁用 SSL 警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 配置 SSL 上下文
ssl_context = ssl.create_default_context()
ssl_context.check_hostname = False
ssl_context.verify_mode = ssl.CERT_NONE

# 设置环境变量优化网络连接
os.environ['HF_HUB_DISABLE_TELEMETRY'] = '1'
os.environ['HF_HUB_DISABLE_PROGRESS_BARS'] = '1'
os.environ['TRANSFORMERS_OFFLINE'] = '0'


class TextToImageModel:
    """文本生成图片模型类 - 使用 Stable Diffusion 模型"""
    
    def __init__(self, model_name: str = "runwayml/stable-diffusion-v1-5"):
        self.model_name = model_name
        self.pipe = None
        self._loaded = False
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.max_retries = 3
        self.retry_delay = 5
        self.model_cache_dir = os.path.expanduser("~/.cache/huggingface/hub")
    
    def load(self) -> None:
        """加载模型 - 带重试机制"""
        if self._loaded:
            return
            
        print(f"正在加载 Stable Diffusion 文本生成图片模型: {self.model_name}")
        print(f"使用设备: {self.device}")
        
        # 尝试加载模型，带重试机制
        for attempt in range(self.max_retries):
            try:
                print(f"尝试加载模型 (第 {attempt + 1}/{self.max_retries} 次)...")
                
                # 使用 Stable Diffusion 模型
                self.pipe = DiffusionPipeline.from_pretrained(
                    self.model_name,
                    torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                    use_safetensors=True,
                    local_files_only=attempt > 0,  # 第二次尝试使用本地文件
                    resume_download=True  # 支持断点续传
                )
                self.pipe.to(self.device)
                
                # 如果使用 torch < 2.0，启用内存优化
                if hasattr(self.pipe, 'enable_xformers_memory_efficient_attention'):
                    try:
                        self.pipe.enable_xformers_memory_efficient_attention()
                        print("已启用 xformers 内存优化")
                    except Exception as e:
                        print(f"无法启用 xformers 优化: {e}")
                
                print("✅ Stable Diffusion 文本生成图片模型加载成功")
                self._loaded = True
                return
                
            except Exception as e:
                print(f"❌ 第 {attempt + 1} 次加载失败: {e}")
                
                if attempt < self.max_retries - 1:
                    print(f"⏳ 等待 {self.retry_delay} 秒后重试...")
                    time.sleep(self.retry_delay)
                else:
                    print("🔄 所有重试都失败了，使用模拟生成器")
                    self.pipe = self._create_mock_generator()
                    self._loaded = True
                    return
    
    def download_model_manually(self) -> bool:
        """手动下载模型文件"""
        try:
            print(f"🔄 正在手动下载模型: {self.model_name}")
            print("这可能需要几分钟时间，请耐心等待...")
            
            # 使用 snapshot_download 下载模型
            local_dir = snapshot_download(
                repo_id=self.model_name,
                cache_dir=self.model_cache_dir,
                resume_download=True,
                local_files_only=False
            )
            
            print(f"✅ 模型下载完成，保存到: {local_dir}")
            return True
            
        except Exception as e:
            print(f"❌ 手动下载失败: {e}")
            return False
    
    def generate_image(self, prompt: str, style: str = "realistic", quality: str = "standard", 
                      num_inference_steps: int = 20, guidance_scale: float = 7.5) -> Image.Image:
        """生成图片"""
        if not self._loaded:
            self.load()
        
        # 构建完整的提示词
        full_prompt = self._build_prompt(prompt, style, quality)
        
        print(f"正在生成图片，提示词: {full_prompt}")
        print(f"推理步数: {num_inference_steps}, 引导强度: {guidance_scale}")
        
        # 生成图片
        if callable(self.pipe):
            # 使用模拟生成器
            image = self.pipe(full_prompt)
        else:
            # 使用 Stable Diffusion 模型
            with torch.inference_mode():
                result = self.pipe(
                    prompt=full_prompt,
                    num_inference_steps=num_inference_steps,
                    guidance_scale=guidance_scale,
                    height=512,  # Stable Diffusion 默认高度
                    width=512,   # Stable Diffusion 默认宽度
                )
                image = result.images[0]
        
        return image
    
    def _build_prompt(self, prompt: str, style: str, quality: str) -> str:
        """构建完整的提示词 - 针对 Stable Diffusion 优化"""
        style_prompts = {
            'realistic': 'photorealistic, high quality, detailed, professional photography',
            'anime': 'anime style, manga, japanese animation, cel shading',
            'oil_painting': 'oil painting, classical art style, brushstrokes, renaissance',
            'watercolor': 'watercolor painting, soft colors, artistic, delicate',
            'digital_art': 'digital art, concept art, professional, clean lines',
            'sketch': 'pencil sketch, black and white, artistic drawing, line art',
            'fantasy': 'fantasy art, magical, ethereal, mystical',
            'sci_fi': 'sci-fi, futuristic, cyberpunk, high tech',
            'portrait': 'portrait, close-up, detailed face, professional portrait'
        }
        
        quality_prompts = {
            'standard': 'good quality, well composed',
            'high': 'high quality, detailed, sharp, professional',
            'ultra': 'ultra high quality, masterpiece, extremely detailed, 8k resolution, best quality'
        }
        
        # Stable Diffusion 特定的负面提示词
        negative_prompts = {
            'realistic': 'blurry, low quality, distorted, deformed',
            'anime': 'realistic, photorealistic, 3d render',
            'oil_painting': 'digital art, anime, cartoon',
            'watercolor': 'oil painting, digital art, sharp lines',
            'digital_art': 'oil painting, watercolor, traditional art',
            'sketch': 'colored, painted, digital art',
            'fantasy': 'realistic, photorealistic, mundane',
            'sci_fi': 'fantasy, medieval, historical',
            'portrait': 'landscape, full body, multiple people'
        }
        
        style_text = style_prompts.get(style, '')
        quality_text = quality_prompts.get(quality, '')
        negative_text = negative_prompts.get(style, 'blurry, low quality')
        
        # 构建完整的提示词
        full_prompt = f"{prompt}, {style_text}, {quality_text}".strip(', ')
        
        return full_prompt
    
    def _create_mock_generator(self):
        """创建模拟的图片生成器 - 模拟 Stable Diffusion 输出格式"""
        def mock_generate(prompt, **kwargs):
            # 创建一个 512x512 的图片（Stable Diffusion 默认尺寸）
            width, height = 512, 512
            image = Image.new('RGB', (width, height), color=(100, 150, 200))
            
            # 添加一些文字到图片上
            draw = ImageDraw.Draw(image)
            
            # 尝试使用默认字体
            try:
                font = ImageFont.load_default()
            except:
                font = None
            
            # 在图片上绘制提示词
            text = f"SD Mock: {prompt[:50]}..."
            text_bbox = draw.textbbox((0, 0), text, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            text_height = text_bbox[3] - text_bbox[1]
            
            x = (width - text_width) // 2
            y = (height - text_height) // 2
            
            draw.text((x, y), text, fill=(255, 255, 255), font=font)
            
            # 添加一些装饰性元素
            draw.rectangle([50, 50, width-50, height-50], outline=(255, 255, 255), width=3)
            
            return image
        
        return mock_generate
