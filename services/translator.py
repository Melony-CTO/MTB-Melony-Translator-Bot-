"""
services/translator.py
deep-translator 기반 번역 (한/태/베 지원)
- googletrans(비공식) → deep-translator(안정적)로 교체
"""
import logging
from deep_translator import GoogleTranslator
from config import TRANSLATE_TO_KO

logger = logging.getLogger(__name__)


def translate(text: str, source_lang: str, target_lang: str) -> str:
    """
    텍스트 번역
    source_lang / target_lang: 'ko', 'th', 'vi'
    """
    try:
        result = GoogleTranslator(source=source_lang, target=target_lang).translate(text)
        return result
    except Exception as e:
        logger.error(f"번역 실패: {e}")
        raise RuntimeError("번역 서비스가 일시적으로 불안정합니다. 다시 시도해주세요.")


def get_target_lang(source_lang: str, user_preference: str = None) -> str:
    """
    감지된 언어 → 번역 목표 언어 결정
    - 태국어/베트남어 → 한국어
    - 한국어 → user_preference (th or vi)
    """
    if source_lang in TRANSLATE_TO_KO:
        return "ko"
    elif source_lang == "ko":
        return user_preference or "th"
    else:
        return "ko"
