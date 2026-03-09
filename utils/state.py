"""
utils/state.py
유저별 설정 저장 (SQLite 영속화)
- 봇 재시작해도 설정 유지
"""
import sqlite3
import os

_DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "state.db")


def _ensure_db():
    os.makedirs(os.path.dirname(_DB_PATH), exist_ok=True)
    conn = sqlite3.connect(_DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS user_prefs (
            user_id INTEGER PRIMARY KEY,
            target_lang TEXT DEFAULT 'th',
            tts_enabled INTEGER DEFAULT 1
        )
    """)
    conn.commit()
    conn.close()


_ensure_db()


def _get_conn():
    return sqlite3.connect(_DB_PATH)


def get_target_lang(user_id: int) -> str:
    conn = _get_conn()
    row = conn.execute("SELECT target_lang FROM user_prefs WHERE user_id = ?", (user_id,)).fetchone()
    conn.close()
    return row[0] if row else "th"


def set_target_lang(user_id: int, lang: str):
    conn = _get_conn()
    conn.execute("""
        INSERT INTO user_prefs (user_id, target_lang)
        VALUES (?, ?)
        ON CONFLICT(user_id) DO UPDATE SET target_lang = excluded.target_lang
    """, (user_id, lang))
    conn.commit()
    conn.close()


def get_tts_enabled(user_id: int) -> bool:
    conn = _get_conn()
    row = conn.execute("SELECT tts_enabled FROM user_prefs WHERE user_id = ?", (user_id,)).fetchone()
    conn.close()
    return bool(row[0]) if row else True


def set_tts_enabled(user_id: int, enabled: bool):
    conn = _get_conn()
    conn.execute("""
        INSERT INTO user_prefs (user_id, tts_enabled)
        VALUES (?, ?)
        ON CONFLICT(user_id) DO UPDATE SET tts_enabled = excluded.tts_enabled
    """, (user_id, int(enabled)))
    conn.commit()
    conn.close()
