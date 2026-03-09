"""
handlers/commands.py
봇 명령어 처리: /start, /lang, /tts, /help
"""
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from utils.state import get_target_lang, set_target_lang, get_tts_enabled, set_tts_enabled

LANG_OPTIONS = {
    "th": "🇹🇭 태국어",
    "vi": "🇻🇳 베트남어",
    "en": "🇺🇸 영어",
    "ja": "🇯🇵 일본어",
}


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = (
        f"안녕하세요, {user.first_name}님! 👋\n\n"
        "🌏 *실시간 통역봇*\n\n"
        "지원 언어:\n"
        "• 🇰🇷 한국어\n"
        "• 🇹🇭 태국어 (기본)\n"
        "• 🇻🇳 베트남어\n"
        "• 🇺🇸 영어\n"
        "• 🇯🇵 일본어\n\n"
        "*1:1 채팅*\n"
        "텍스트 또는 음성을 보내면 자동 번역 + 음성 답변\n\n"
        "*그룹 채팅*\n"
        "봇을 그룹에 추가하면 모든 메시지를 자동 번역\n"
        "(한국어 ↔ 설정 언어 양방향)\n\n"
        "⚙️ 명령어:\n"
        "/lang - 번역 방향 설정\n"
        "/tts - 음성 답변 ON/OFF\n"
        "/help - 도움말"
    )
    await update.message.reply_text(text, parse_mode="Markdown")


async def cmd_lang(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """한국어 입력 시 번역할 목표 언어 선택"""
    user_id = update.effective_user.id
    current = get_target_lang(user_id)
    current_name = LANG_OPTIONS.get(current, current)

    keyboard = [
        [
            InlineKeyboardButton("🇹🇭 태국어", callback_data="set_lang_th"),
            InlineKeyboardButton("🇻🇳 베트남어", callback_data="set_lang_vi"),
        ],
        [
            InlineKeyboardButton("🇺🇸 영어", callback_data="set_lang_en"),
            InlineKeyboardButton("🇯🇵 일본어", callback_data="set_lang_ja"),
        ],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        f"현재 설정: *{current_name}*\n한국어 입력 시 번역할 언어를 선택하세요:",
        parse_mode="Markdown",
        reply_markup=reply_markup,
    )


async def callback_set_lang(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """인라인 버튼 콜백 - 언어 설정"""
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    lang = query.data.replace("set_lang_", "")
    set_target_lang(user_id, lang)
    lang_name = LANG_OPTIONS.get(lang, lang)

    await query.edit_message_text(
        f"✅ 설정 완료: 한국어 → *{lang_name}* 로 번역됩니다.",
        parse_mode="Markdown",
    )


async def cmd_tts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """음성 답변 ON/OFF 토글"""
    user_id = update.effective_user.id
    current = get_tts_enabled(user_id)

    keyboard = [
        [
            InlineKeyboardButton(
                "🔊 음성 ON" + (" ✓" if current else ""),
                callback_data="set_tts_1",
            ),
            InlineKeyboardButton(
                "🔇 음성 OFF" + (" ✓" if not current else ""),
                callback_data="set_tts_0",
            ),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    status = "🔊 ON" if current else "🔇 OFF"
    await update.message.reply_text(
        f"현재 음성 답변: *{status}*\n번역 결과를 음성으로도 받을지 선택하세요:",
        parse_mode="Markdown",
        reply_markup=reply_markup,
    )


async def callback_set_tts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """인라인 버튼 콜백 - TTS 설정"""
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    enabled = query.data == "set_tts_1"
    set_tts_enabled(user_id, enabled)

    status = "🔊 ON" if enabled else "🔇 OFF"
    await query.edit_message_text(
        f"✅ 음성 답변: *{status}*",
        parse_mode="Markdown",
    )


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "📖 *사용 안내*\n\n"
        "/start - 봇 시작\n"
        "/lang - 번역 방향 설정 (태/베/영/일)\n"
        "/tts - 음성 답변 ON/OFF\n"
        "/help - 도움말\n\n"
        "*자동 감지 규칙*\n"
        "• 외국어 입력 → 한국어로 번역\n"
        "• 한국어 입력 → /lang 설정 언어로 번역\n\n"
        "*지원 언어*\n"
        "🇰🇷 한국어 / 🇹🇭 태국어 / 🇻🇳 베트남어 / 🇺🇸 영어 / 🇯🇵 일본어\n\n"
        "*입력 방식*\n"
        "• 🎙️ 음성 메시지\n"
        "• ✏️ 텍스트\n\n"
        "*그룹 채팅*\n"
        "봇을 그룹에 초대하면 자동으로 양방향 번역!\n"
        "(BotFather에서 Group Privacy OFF 필요)"
    )
    await update.message.reply_text(text, parse_mode="Markdown")
