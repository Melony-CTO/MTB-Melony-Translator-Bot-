"""
services/stt.py
faster-whisper 기반 STT - Apple Silicon(M4 Max) 최적화
"""
import subprocess
import os
from config import WHISPER_MODEL

from faster_whisper import WhisperModel

print(f"[STT] faster-whisper 모델 로딩: {WHISPER_MODEL} ...")
_model = WhisperModel(WHISPER_MODEL, device="auto", compute_type="float16")
print("[STT] 모델 로딩 완료")


def convert_to_wav(input_path: str) -> str:
    """ogg/mp3 → wav 변환 (ffmpeg)"""
    wav_path = input_path.rsplit(".", 1)[0] + ".wav"
    subprocess.run(
        ["ffmpeg", "-y", "-i", input_path, "-ar", "16000", "-ac", "1", wav_path],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )
    return wav_path


def transcribe(audio_path: str) -> tuple[str, str]:
    """
    음성 파일 → (텍스트, 감지된 언어코드)
    지원: ko / th / vi
    """
    wav_path = convert_to_wav(audio_path)
    try:
        segments, info = _model.transcribe(wav_path, beam_size=5)
        text = " ".join(seg.text.strip() for seg in segments)
        lang = info.language  # 'ko', 'th', 'vi' 등
        return text, lang
    finally:
        if os.path.exists(wav_path):
            os.unlink(wav_path)
