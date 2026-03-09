"""
services/tts.py
Edge-TTS 기반 음성 합성 (무료, 무제한)
- ElevenLabs(유료) → Edge-TTS(무료)로 교체
"""
import asyncio
import logging
import edge_tts
from config import EDGE_TTS_VOICES

logger = logging.getLogger(__name__)


async def synthesize_async(text: str, lang: str, out_path: str) -> str:
    """
    텍스트 → 음성 파일 생성 (MP3) - 비동기
    lang: 'ko', 'th', 'vi'
    out_path: 저장할 파일 경로 (.mp3)
    """
    voice = EDGE_TTS_VOICES.get(lang)
    if not voice:
        raise ValueError(f"[TTS] '{lang}' 언어의 Edge-TTS 음성이 설정되지 않았습니다.")

    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(out_path)
    return out_path


def synthesize(text: str, lang: str, out_path: str) -> str:
    """동기 래퍼 (기존 코드 호환)"""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                future = pool.submit(asyncio.run, synthesize_async(text, lang, out_path))
                return future.result()
        else:
            return asyncio.run(synthesize_async(text, lang, out_path))
    except Exception as e:
        logger.error(f"TTS 실패: {e}")
        raise
