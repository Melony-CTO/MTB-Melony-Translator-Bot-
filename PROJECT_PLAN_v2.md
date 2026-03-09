# 실시간 통역봇 (TranslatorBot) 프로젝트 계획서 v2
> v1 대비 변경: 4개 AI 피드백 반영 (Claude, ChatGPT, Gemini, Grok)
> 작성일: 2026-03-10
> 용도: 태국/베트남 여행 통역 (5일, 3명)

---

## 1. 프로젝트 개요

| 항목 | 내용 |
|------|------|
| 목적 | 한국어 ↔ 태국어/베트남어 실시간 통역 텔레그램 봇 |
| 서버 | Mac Studio (M4 Max, 64GB) — 상시 가동 |
| 메신저 | Telegram Bot API |
| STT | **faster-whisper (turbo 모델, 로컬)** ← v1: openai-whisper large-v3 |
| 번역 | **deep-translator (Google 백엔드)** ← v1: googletrans |
| TTS | **Edge-TTS (무료, 무제한)** ← v1: ElevenLabs (유료) |
| 언어 | Python 3.11+ |
| 월 비용 | **$0 (완전 무료)** |

---

## 2. v1 대비 변경사항 요약

| # | v1 | v2 | 변경 이유 |
|---|----|----|----------|
| 1 | googletrans (비공식) | **deep-translator** | IP 차단 위험 제거, fallback 지원 |
| 2 | openai-whisper large-v3 | **faster-whisper turbo** | 속도 2~3배 향상, 메모리 절약 |
| 3 | state.py (메모리) | **state.py (SQLite)** | 봇 재시작 시 설정 유지 |
| 4 | ElevenLabs (유료 $5~/월) | **Edge-TTS (무료, 무제한)** | 여행 5일 용도 → 비용 $0 |
| 5 | 에러 시 크래시 | **fallback + 사용자 안내 메시지** | 안정성 확보 |

---

## 3. 시스템 아키텍처

```
사용자 (텔레그램)
    │
    ▼
┌───────────────────────────────────────────────┐
│         Telegram Bot (python-telegram-bot)     │
├───────────────────────────────────────────────┤
│                                               │
│  [음성 입력]              [텍스트 입력]         │
│      │                        │               │
│      ▼                        ▼               │
│  ┌──────────────┐     ┌────────────┐          │
│  │ faster-whisper│     │ langdetect │          │
│  │  turbo (로컬) │     │ 언어 감지   │          │
│  └──────┬───────┘     └─────┬──────┘          │
│         │                   │                 │
│         └───────┬───────────┘                 │
│                 ▼                             │
│        ┌────────────────┐                     │
│        │ deep-translator │                     │
│        │ (Google 백엔드)  │                     │
│        └────────┬───────┘                     │
│                 ▼                             │
│        ┌────────────────┐                     │
│        │   Edge-TTS     │                     │
│        │ (무료, 무제한)  │                     │
│        └────────┬───────┘                     │
│                 ▼                             │
│     번역 텍스트 + 음성 응답                     │
└───────────────────────────────────────────────┘
    │
    ▼
사용자 (텔레그램)
```

---

## 4. 디렉토리 구조

```
translatorbot/
├── main.py                 # 진입점 (봇 시작)
├── config.py               # 환경변수 & 설정
├── requirements.txt        # Python 의존성
├── .env                    # API 키 (비공개)
├── .env.example            # API 키 템플릿
├── setup.sh                # 최초 설치 스크립트
├── com.translatorbot.plist # macOS 자동 시작 (launchd)
├── handlers/               # 텔레그램 메시지 핸들러
│   ├── __init__.py
│   ├── voice.py            # 음성 메시지 처리
│   ├── text.py             # 텍스트 메시지 처리
│   └── commands.py         # /start, /lang, /help, /tts
├── services/               # 핵심 서비스
│   ├── __init__.py
│   ├── stt.py              # faster-whisper STT (turbo)
│   ├── translator.py       # deep-translator (Google 백엔드)
│   └── tts.py              # Edge-TTS (무료, 무제한)
├── utils/
│   ├── __init__.py
│   └── state.py            # 유저 설정 (SQLite 영속화)
├── data/
│   └── state.db            # 유저 설정 DB
└── logs/
```

---

## 5. 처리 흐름

### 5-1. 음성 메시지 흐름

```
1. 사용자가 음성 메시지 전송
2. "번역 중..." Typing action 표시
3. 텔레그램에서 ogg 파일 다운로드
4. ffmpeg로 wav 변환 (16kHz, mono)
5. faster-whisper turbo → 텍스트 + 언어 감지 (ko/th/vi)
   └─ 실패 시: "음성 인식에 실패했습니다. 다시 시도해주세요." 안내
6. 번역 방향 결정:
   - 태국어/베트남어 감지 → 한국어로 번역
   - 한국어 감지 → 유저 설정 언어로 번역 (기본 태국어)
7. deep-translator로 번역
   └─ 실패 시: "번역 서비스가 일시적으로 불안정합니다." 안내
8. 번역 텍스트를 텍스트 메시지로 전송
9. TTS 활성화 상태이면:
   a. Edge-TTS → MP3 생성 (무료, 무제한)
   b. 음성 메시지로 전송
   └─ 실패 시: 텍스트만 전송 (TTS 없이 동작)
```

### 5-2. 텍스트 메시지 흐름

```
1. 사용자가 텍스트 메시지 전송
2. langdetect로 언어 감지
   └─ Whisper detected_language 보조 활용 (음성일 때)
3. 번역 방향 결정 (위와 동일)
4. deep-translator로 번역
5. 번역 텍스트 + TTS 음성 응답 (TTS 활성화 시)
```

---

## 6. 필요 API 키 및 설정

| 서비스 | 필요 항목 | 비용 | 비고 |
|--------|----------|------|------|
| Telegram | Bot Token | 무료 | @BotFather에서 생성 |
| Edge-TTS | 없음 | 무료 | API 키 불필요, 무제한 |
| deep-translator | 없음 | 무료 | API 키 불필요 |
| faster-whisper | 없음 (로컬) | 무료 | M4 Max에서 로컬 실행 |

**API 키가 필요한 서비스: Telegram Bot Token 1개뿐!**

---

## 7. 봇 명령어

| 명령어 | 기능 |
|--------|------|
| `/start` | 봇 시작 & 안내 메시지 |
| `/lang` | 번역 방향 설정 (한→태 / 한→베 선택) |
| `/tts` | TTS 음성 응답 on/off 토글 (기본: on) |
| `/help` | 도움말 |

---

## 8. 기술 선택 근거

### deep-translator vs googletrans

| | googletrans (v1) | deep-translator (v2) |
|---|---|---|
| API 유형 | 비공식 (역공학) | 안정적 래퍼 |
| IP 차단 위험 | **높음** | 낮음 |
| fallback | 없음 | Google → Microsoft → 기타 자동 전환 |
| 태국어/베트남어 | 지원 | 지원 |
| API 키 | 불필요 | 불필요 |

```python
# deep-translator 사용법
from deep_translator import GoogleTranslator
result = GoogleTranslator(source='ko', target='th').translate("안녕하세요")
```

### faster-whisper turbo vs openai-whisper large-v3

| | large-v3 (v1) | turbo (v2) |
|---|---|---|
| 정확도 | 최고 | 준수 (실사용 충분) |
| 10초 음성 처리 | 3~5초 | **1~2초** |
| 메모리 | 높음 | 낮음 |
| 라이브러리 | openai-whisper | **faster-whisper** (CTranslate2) |

```python
# faster-whisper 사용법
from faster_whisper import WhisperModel
model = WhisperModel("turbo", device="auto", compute_type="float16")
segments, info = model.transcribe("audio.wav")
```

### Edge-TTS (ElevenLabs 대체)

| | ElevenLabs (v1) | Edge-TTS (v2) |
|---|---|---|
| 비용 | $5~22/월 | **무료** |
| 한도 | 30,000~100,000자 | **무제한** |
| API 키 | 필요 | **불필요** |
| 속도 | 1~3초 (API 왕복) | **~0.5초** |
| 음질 | 최상 | 좋음 (여행용 충분) |
| 한국어 | 지원 | ko-KR-HyunsuMultilingualNeural |
| 태국어 | 지원 | th-TH-PremwadeeNeural |
| 베트남어 | 지원 | vi-VN-HoaiMyNeural |

```python
# Edge-TTS 사용법
import edge_tts
communicate = edge_tts.Communicate("สวัสดีครับ", "th-TH-PremwadeeNeural")
await communicate.save("output.mp3")
```

### state.py SQLite 영속화

```python
# 메모리 → SQLite 변경
import sqlite3

class UserState:
    def __init__(self, db_path="data/state.db"):
        self.conn = sqlite3.connect(db_path)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS user_prefs (
                user_id INTEGER PRIMARY KEY,
                target_lang TEXT DEFAULT 'th',
                tts_enabled INTEGER DEFAULT 1
            )
        """)
```

---

## 9. 에러 핸들링 전략

| 서비스 | 에러 상황 | 대응 |
|--------|----------|------|
| **STT** | Whisper 언어 오인식 | detected_language 신뢰도 < 0.7 → 유저에게 확인 요청 |
| **STT** | 음성 인식 실패 | "음성을 인식하지 못했습니다. 다시 시도해주세요." |
| **번역** | deep-translator 타임아웃 | 3초 타임아웃 + 1회 재시도 → 실패 시 안내 메시지 |
| **TTS** | Edge-TTS 서버 오류 | 텍스트만 전송 (TTS 없이 동작) |
| **TTS** | 인터넷 끊김 | 텍스트만 전송 + "인터넷 연결을 확인해주세요" |
| **공통** | 예상치 못한 에러 | 로깅 + "일시적인 오류가 발생했습니다" 안내 |

핵심 원칙: **번역 텍스트는 항상 전달. TTS는 실패해도 봇은 멈추지 않음.**

---

## 10. 비용 추정 (월간)

| 항목 | 비용 | 비고 |
|------|------|------|
| Telegram | $0 | 무료 |
| deep-translator | $0 | 무료 (API 키 불필요) |
| faster-whisper | $0 | 로컬 실행 |
| Edge-TTS | $0 | 무료, 무제한 |
| **합계** | **$0/월** | **완전 무료** |

> 여행 5일 × 3명 × 무제한 = **$0**

---

## 11. 설치 및 실행 절차

### Step 1: 환경 설치
```bash
cd "/Users/jangs/Documents/멜로니_프로그램/2026-03-09 translatorbot"
bash setup.sh
```

### Step 2: requirements.txt (v2 업데이트)
```
python-telegram-bot==20.7
faster-whisper
deep-translator
edge-tts
python-dotenv
langdetect
```

### Step 3: .env 파일 설정
```bash
cp .env.example .env
nano .env
# → TELEGRAM_TOKEN, ELEVENLABS_API_KEY, VOICE_ID 3개 입력
```

### Step 4: 테스트 실행
```bash
python3 main.py
```

### Step 5: Mac Studio 자동 시작 등록
```bash
cp com.translatorbot.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.translatorbot.plist
```

---

## 12. 향후 확장 가능 사항

- [ ] 그룹 채팅 지원 (reply 기반 번역)
- [ ] /conversation 대화 모드 (A:한국어↔B:태국어 자동 번역)
- [ ] 음성 클론 (ElevenLabs Voice Cloning)
- [ ] 대화 기록 저장 및 검색 기능
- [ ] 번역 품질 피드백 버튼
- [ ] Whisper streaming STT (말하는 중 번역)
- [ ] ElevenLabs TTS 업그레이드 (음성 클론 시 전환)
- [ ] 로컬 TTS 대체 (Coqui TTS) — 오프라인 동작
- [ ] Google Cloud Translation API 전환 (무료 한도 초과 시)

---

## 13. v1 → v2 피드백 반영 기록

| 출처 | 피드백 | 반영 |
|------|--------|------|
| 클로드+GPT+제미나이+그록 | googletrans → 안정적 대안 | ✅ deep-translator 채택 |
| 클로드+GPT+그록 | Whisper 모델 속도 이슈 | ✅ faster-whisper turbo 채택 |
| 클로드 | state.py SQLite 영속화 | ✅ 반영 |
| GPT+그록 | ElevenLabs 비용 관리 | ✅ TTS on/off + 캐싱 |
| 클로드+그록 | 에러 핸들링 전략 | ✅ 섹션 9 추가 |
| 제미나이 | faster-whisper 추천 | ✅ 반영 |
| 제미나이 | Typing action UX | ✅ 흐름에 반영 |
| GPT | Google Cloud Translation | 보류 (개인용이라 무료로 충분) |
| GPT | /conversation 대화 모드 | 보류 (향후 확장에 추가) |
| GPT | Streaming STT | 보류 (향후 확장에 추가) |
| 그록 | LibreTranslate 자체 호스팅 | 보류 (품질 이슈) |
