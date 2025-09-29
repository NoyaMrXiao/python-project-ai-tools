"""
文本转语音服务
"""
from typing import Any, Dict, Optional
import base64
import io

try:
    # Prefer TTS pipeline from transformers if available
    from transformers import pipeline  # type: ignore
except Exception:  # pragma: no cover
    pipeline = None  # type: ignore


class TextToAudioService:
    """文本转语音服务类。

    优先使用 `transformers` 的 TTS pipeline。如果不可用，返回错误信息。
    输出为 base64 编码的 WAV 音频数据，便于前端播放与下载。
    """

    def __init__(self) -> None:
        self._tts = None
        self._default_model = "facebook/mms-tts-zh"

    def get_default_model_name(self) -> str:
        return self._default_model

    def preload_model(self, model_name: Optional[str] = None) -> Dict[str, Any]:
        """预加载模型，以减少首次调用延迟。"""
        if pipeline is None:
            return {"success": False, "error": "未安装transformers或不支持的版本"}

        try:
            chosen = model_name or self._default_model
            self._tts = pipeline("text-to-speech", model=chosen)
            return {"success": True, "model": chosen}
        except Exception as e:  # pragma: no cover
            return {"success": False, "error": str(e)}

    def generate_audio(self, text: str, voice: Optional[str] = None, model_name: Optional[str] = None) -> Dict[str, Any]:
        """将文本生成语音，返回 { success, audio(base64 wav), model }。"""
        if not text or not text.strip():
            return {"success": False, "error": "请输入要合成的文本"}

        if pipeline is None:
            return {"success": False, "error": "未安装transformers或该环境不支持TTS"}

        try:
            # 准备模型
            chosen = model_name or self._default_model
            if self._tts is None:
                preload = self.preload_model(chosen)
                if not preload.get("success"):
                    return preload

            # 一些TTS模型支持 speaker/voice 选择，这里尽量传递，若不支持会被忽略
            kwargs: Dict[str, Any] = {}
            if voice:
                kwargs["voice"] = voice

            result = self._tts(text, **kwargs)  # type: ignore

            # 期望 result 包含 audio 或者可以获取到音频数据
            # 常见输出：{"audio": np.ndarray (float32), "sampling_rate": 16000}
            audio = result.get("audio") if isinstance(result, dict) else None
            sampling_rate = result.get("sampling_rate") if isinstance(result, dict) else 16000
            if audio is None:
                return {"success": False, "error": "TTS生成失败，未获得音频数据"}

            # 将 float32 PCM 写入 WAV
            try:
                import soundfile as sf  # type: ignore
            except Exception:  # 如果没有soundfile，退回到scipy
                try:
                    from scipy.io.wavfile import write as wav_write  # type: ignore
                    buffer = io.BytesIO()
                    # scipy 需要 int16
                    import numpy as np  # type: ignore
                    pcm16 = (audio * 32767.0).clip(-32768, 32767).astype("int16")
                    wav_write(buffer, sampling_rate, pcm16)
                    wav_bytes = buffer.getvalue()
                except Exception as e:  # pragma: no cover
                    return {"success": False, "error": f"写入WAV失败: {e}"}
            else:
                buffer = io.BytesIO()
                sf.write(buffer, audio, sampling_rate, format="WAV")
                wav_bytes = buffer.getvalue()

            audio_base64 = base64.b64encode(wav_bytes).decode("utf-8")
            return {"success": True, "audio": audio_base64, "model": chosen}
        except Exception as e:  # pragma: no cover
            return {"success": False, "error": str(e)}


