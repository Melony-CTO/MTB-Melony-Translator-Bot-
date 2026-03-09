"""
main.py
실시간 통역봇 - 한국어 ↔ 태국어/베트남어
1:1 채팅 + 그룹 채팅 지원
Mac Studio M4 Max 서버 실행
"""
import logging
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)
from config import TELEGRAM_TOKEN
from handlers.voice import handle_voice
from handlers.text import handle_text
from handlers.commands import (
    cmd_start, cmd_lang, cmd_tts, cmd_help,
    callback_set_lang, callback_set_tts,
)

logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


def main():
    if not TELEGRAM_TOKEN:
        raise ValueError("TELEGRAM_TOKEN이 .env에 설정되지 않았습니다.")

    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    # ── 명령어 핸들러 ──────────────────────────────────────────────
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("lang", cmd_lang))
    app.add_handler(CommandHandler("tts", cmd_tts))
    app.add_handler(CommandHandler("help", cmd_help))

    # ── 인라인 버튼 콜백 ───────────────────────────────────────────
    app.add_handler(CallbackQueryHandler(callback_set_lang, pattern="^set_lang_"))
    app.add_handler(CallbackQueryHandler(callback_set_tts, pattern="^set_tts_"))

    # ── 메시지 핸들러 (1:1 + 그룹 모두 처리) ──────────────────────
    app.add_handler(MessageHandler(filters.VOICE | filters.AUDIO, handle_voice))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    logger.info("✅ 통역봇 시작! (한국어 ↔ 태국어/베트남어)")
    logger.info("📌 1:1 채팅 + 그룹 채팅 지원")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
