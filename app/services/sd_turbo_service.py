"""
SD-Turbo 文生图/图生图服务
"""
import io
import base64
from typing import Optional, Tuple, Dict, Any

import torch
from PIL import Image
from diffusers import AutoPipelineForText2Image, AutoPipelineForImage2Image


def _select_device() -> Tuple[str, torch.dtype]:
    """优先使用 CUDA，其次 MPS，否则 CPU。CUDA/MPS 使用 float16，CPU 使用 float32。"""
    if torch.cuda.is_available():
        return "cuda", torch.float16
    if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
        return "mps", torch.float16
    return "cpu", torch.float32


class SDTurboService:
    """封装 SD-Turbo 的 T2I 与 I2I 推理逻辑，并做简易缓存。"""

    def __init__(self, model_name: str = "stabilityai/sd-turbo"):
        self.model_name = model_name
        self._device, self._dtype = _select_device()
        self._t2i = None
        self._i2i = None

    def _ensure_t2i(self):
        if self._t2i is None:
            self._t2i = AutoPipelineForText2Image.from_pretrained(
                self.model_name,
                torch_dtype=self._dtype,
                variant="fp16",
            )
            self._t2i.to(self._device)

    def _ensure_i2i(self):
        if self._i2i is None:
            self._i2i = AutoPipelineForImage2Image.from_pretrained(
                self.model_name,
                torch_dtype=self._dtype,
                variant="fp16",
            )
            self._i2i.to(self._device)

    @staticmethod
    def _to_base64_png(image: Image.Image) -> str:
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        buffer.seek(0)
        return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("utf-8")

    def text_to_image(
        self,
        prompt: str,
        width: int = 512,
        height: int = 512,
        num_inference_steps: int = 1,
        guidance_scale: float = 0.0,
        seed: Optional[int] = None,
    ) -> Dict[str, Any]:
        if not prompt or not prompt.strip():
            return {"success": False, "error": "prompt 不能为空"}

        self._ensure_t2i()
        generator = torch.Generator(device=self._device)
        if seed is not None:
            generator = generator.manual_seed(int(seed))

        image = self._t2i(
            prompt=prompt,
            num_inference_steps=int(num_inference_steps) if num_inference_steps else 1,
            guidance_scale=0.0 if guidance_scale is None else float(guidance_scale),
            width=int(width) if width else 512,
            height=int(height) if height else 512,
            generator=generator,
        ).images[0]

        return {
            "success": True,
            "image": self._to_base64_png(image),
            "device": self._device,
            "dtype": str(self._dtype),
            "model": self.model_name,
        }

    def image_to_image(
        self,
        prompt: str,
        init_image: Image.Image,
        width: int = 512,
        height: int = 512,
        num_inference_steps: int = 2,
        strength: float = 0.5,
        guidance_scale: float = 0.0,
        seed: Optional[int] = None,
    ) -> Dict[str, Any]:
        if not prompt or not prompt.strip():
            return {"success": False, "error": "prompt 不能为空"}
        if init_image is None:
            return {"success": False, "error": "缺少初始图片"}

        # SD-Turbo I2I 要求 steps * strength >= 1
        steps = int(num_inference_steps) if num_inference_steps else 2
        strg = float(strength) if strength is not None else 0.5
        if steps * strg < 1.0:
            return {"success": False, "error": "num_inference_steps * strength 必须 >= 1"}

        self._ensure_i2i()

        if width and height:
            init_image = init_image.resize((int(width), int(height)))

        generator = torch.Generator(device=self._device)
        if seed is not None:
            generator = generator.manual_seed(int(seed))

        image = self._i2i(
            prompt,
            image=init_image,
            num_inference_steps=steps,
            strength=strg,
            guidance_scale=0.0 if guidance_scale is None else float(guidance_scale),
            generator=generator,
        ).images[0]

        return {
            "success": True,
            "image": self._to_base64_png(image),
            "device": self._device,
            "dtype": str(self._dtype),
            "model": self.model_name,
        }


