import os
from dotenv import load_dotenv

load_dotenv()

# ── API Keys ───────────────────────────────────────────────────────────────────
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

# ── Whisper ────────────────────────────────────────────────────────────────────
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "turbo")

# ── Edge-TTS 음성 설정 ────────────────────────────────────────────────────────
EDGE_TTS_VOICES = {
    "ko": "ko-KR-HyunsuMultilingualNeural",
    "th": "th-TH-PremwadeeNeural",
    "vi": "vi-VN-HoaiMyNeural",
    "en": "en-US-AriaNeural",
    "ja": "ja-JP-NanamiNeural",
}

# ── 지원 언어 정의 ─────────────────────────────────────────────────────────────
SUPPORTED_LANGS = {
    "ko": ("ko", "ko", "한국어"),
    "th": ("th", "th", "태국어"),
    "vi": ("vi", "vi", "베트남어"),
    "en": ("en", "en", "영어"),
    "ja": ("ja", "ja", "일본어"),
}

# 번역 방향: 외국어 → 한국어
TRANSLATE_TO_KO = {"th", "vi", "en", "ja"}

# 기본 타겟 언어 (태국어)
DEFAULT_TARGET_LANG = "th"
