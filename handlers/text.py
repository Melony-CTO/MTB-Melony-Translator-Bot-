"""
handlers/text.py
텔레그램 텍스트 메시지 처리 (1:1 + 그룹 채팅 지원)
"""
import os
import re
import tempfile
import logging
from langdetect import detect, LangDetectException
from telegram import Update
from telegram.ext import ContextTypes
from telegram.constants import ChatAction

from services.translator import translate, get_target_lang as resolve_target
from services.tts import synthesize
from utils.state import get_target_lang, get_tts_enabled
from config import SUPPORTED_LANGS

logger = logging.getLogger(__name__)

# 번역 불필요 메시지 필터
MIN_CHARS = 3
_EMOJI_ONLY = re.compile(
    r"^[\s\U0001f600-\U0001f64f\U0001f300-\U0001f5ff"
    r"\U0001f680-\U0001f6ff\U0001f1e0-\U0001f1ff"
    r"\u2600-\u26ff\u2700-\u27bf\U0001f900-\U0001f9ff"
    r"\U0001fa00-\U0001fa6f\U0001fa70-\U0001faff]+$"
)


def _should_skip(text: str) -> bool:
    """번역할 필요 없는 메시지인지 판별"""
    if len(text) < MIN_CHARS:
        return True
    if _EMOJI_ONLY.match(text):
        return True
    return False


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message

    # ── 봇 자기 메시지 무시 (그룹 무한루프 방지) ──────────────────
    if msg.from_user.id == context.bot.id:
        return

    user_id = msg.from_user.id
    chat_id = msg.chat_id
    text = msg.text.strip()

    if not text or _should_skip(text):
        return

    await context.bot.send_chat_action(chat_id, ChatAction.TYPING)

    try:
        # ── 1. 언어 감지 ───────────────────────────────────────────
        try:
            detected_lang = detect(text)
            detected_lang = detected_lang.split("-")[0]
        except LangDetectException:
            detected_lang = "ko"

        if detected_lang not in SUPPORTED_LANGS:
            detected_lang = "ko"

        # ── 2. 번역 ────────────────────────────────────────────────
        user_pref = get_target_lang(user_id)
        target_lang = resolve_target(detected_lang, user_pref)
        target_lang_name = SUPPORTED_LANGS.get(target_lang, ("", "", target_lang))[2]

        translated_text = translate(text, detected_lang, target_lang)
        await msg.reply_text(f"🌐 [{target_lang_name}]\n{translated_text}")

        # ── 3. TTS (사용자 설정에 따라) ────────────────────────────
        if get_tts_enabled(user_id):
            await context.bot.send_chat_action(chat_id, ChatAction.RECORD_VOICE)
            tts_path = tempfile.mktemp(suffix=".mp3")
            try:
                synthesize(translated_text, target_lang, tts_path)
                with open(tts_path, "rb") as audio_file:
                    await msg.reply_voice(audio_file)
            finally:
                if os.path.exists(tts_path):
                    os.unlink(tts_path)

    except Exception as e:
        logger.error(f"텍스트 처리 오류: {e}", exc_info=True)
        try:
            await msg.reply_text("❌ 번역 중 오류가 발생했습니다. 다시 시도해주세요.")
        except Exception:
            pass
