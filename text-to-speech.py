# Use a pipeline as a high-level helper
from transformers import pipeline
import os
import sys
import numpy as np
import wave

pipe = pipeline(
    "text-to-speech",
    model="microsoft/VibeVoice-1.5B",
    trust_remote_code=True,
)


def synthesize_to_wav(text: str, output_path: str = "output/tts_output.wav") -> str:
    """Run TTS inference and save audio to a WAV file.

    Args:
        text: Input text to synthesize.
        output_path: Path to save the resulting WAV file.

    Returns:
        The absolute path to the saved WAV file.
    """
    if not text or not text.strip():
        raise ValueError("文本不能为空")

    result = pipe(text)

    # Expect a dict with keys: audio (np.ndarray/torch.Tensor/list) and sampling_rate (int)
    if isinstance(result, dict):
        audio = result.get("audio")
        sampling_rate = int(result.get("sampling_rate", 16000))
    else:
        # Fallback: try to unpack or coerce
        try:
            audio, sampling_rate = result  # type: ignore[misc]
            sampling_rate = int(sampling_rate)
        except Exception:
            raise RuntimeError("未能从推理结果中解析音频数据与采样率")

    # Convert to numpy array
    if hasattr(audio, "cpu") and hasattr(audio, "numpy"):
        audio = audio.cpu().numpy()
    else:
        audio = np.asarray(audio)

    # Ensure 2D shape (num_samples, num_channels)
    if audio.ndim == 1:
        audio = np.expand_dims(audio, axis=1)
    elif audio.ndim > 2:
        audio = np.reshape(audio, (audio.shape[0], -1))

    # Convert to int16 PCM
    if audio.dtype != np.int16:
        # Most models output float32 in [-1, 1]
        audio = np.clip(audio, -1.0, 1.0)
        audio = (audio * 32767.0).astype(np.int16)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # Write WAV
    num_channels = 1 if audio.ndim == 1 else audio.shape[1]
    with wave.open(output_path, "wb") as wf:
        wf.setnchannels(num_channels)
        wf.setsampwidth(2)  # 16-bit
        wf.setframerate(sampling_rate)
        wf.writeframes(audio.tobytes())

    return os.path.abspath(output_path)


def main() -> None:
    # Text from CLI arg or prompt
    if len(sys.argv) > 1:
        input_text = " ".join(sys.argv[1:])
    else:
        input_text = input("请输入要合成的文本: ").strip()

    out_path = os.getenv("TTS_OUTPUT", "output/tts_output.wav")
    saved = synthesize_to_wav(input_text, out_path)
    print(f"已生成语音文件: {saved}")


if __name__ == "__main__":
    main()
