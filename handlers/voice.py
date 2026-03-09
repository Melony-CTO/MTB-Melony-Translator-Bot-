"""
handlers/voice.py
텔레그램 음성 메시지 처리 (1:1 + 그룹 채팅 지원)
"""
import os
import tempfile
import logging
from telegram import Update
from telegram.ext import ContextTypes
from telegram.constants import ChatAction

from services.stt import transcribe
from services.translator import translate, get_target_lang as resolve_target
from services.tts import synthesize
from utils.state import get_target_lang, get_tts_enabled
from config import SUPPORTED_LANGS

logger = logging.getLogger(__name__)


async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message

    # ── 봇 자기 메시지 무시 (그룹 무한루프 방지) ──────────────────
    if msg.from_user.id == context.bot.id:
        return

    user_id = msg.from_user.id
    chat_id = msg.chat_id

    await context.bot.send_chat_action(chat_id, ChatAction.TYPING)
    status_msg = await msg.reply_text("🎙️ 음성 인식 중...")

    try:
        # ── 1. 음성 파일 다운로드 ──────────────────────────────────
        voice = msg.voice or msg.audio
        file_obj = await context.bot.get_file(voice.file_id)

        suffix = ".ogg" if msg.voice else ".mp3"
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            await file_obj.download_to_drive(tmp.name)
            audio_path = tmp.name

        # ── 2. STT ─────────────────────────────────────────────────
        original_text, detected_lang = transcribe(audio_path)
        os.unlink(audio_path)

        if not original_text.strip():
            await status_msg.edit_text("⚠️ 음성을 인식하지 못했습니다. 다시 시도해주세요.")
            return

        lang_name = SUPPORTED_LANGS.get(detected_lang, (None, None, detected_lang))[2]
        await status_msg.edit_text(f"🎙️ 원문 [{lang_name}]\n{original_text}")

        # ── 3. 번역 ────────────────────────────────────────────────
        user_pref = get_target_lang(user_id)
        target_lang = resolve_target(detected_lang, user_pref)
        target_lang_name = SUPPORTED_LANGS.get(target_lang, ("", "", target_lang))[2]

        translated_text = translate(original_text, detected_lang, target_lang)
        await msg.reply_text(f"🌐 번역 [{target_lang_name}]\n{translated_text}")

        # ── 4. TTS (사용자 설정에 따라) ────────────────────────────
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
        logger.error(f"음성 처리 오류: {e}", exc_info=True)
        try:
            await status_msg.edit_text("❌ 음성 처리 중 오류가 발생했습니다. 다시 시도해주세요.")
        except Exception:
            pass
