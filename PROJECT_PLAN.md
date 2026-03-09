# 실시간 통역봇 (TranslatorBot) 프로젝트 계획서

## 1. 프로젝트 개요

| 항목 | 내용 |
|------|------|
| 목적 | 한국어 ↔ 태국어/베트남어 실시간 통역 텔레그램 봇 |
| 서버 | Mac Studio (M4 Max) — 상시 가동 |
| 메신저 | Telegram Bot API |
| STT | OpenAI Whisper (large-v3, 로컬 실행) |
| 번역 | Google Translate (무료, 태국어/베트남어 지원) |
| TTS | ElevenLabs (eleven_multilingual_v2, 유료) |
| 언어 | Python 3.11+ |

## 2. 시스템 아키텍처

```
사용자 (텔레그램)
    │
    ▼
┌─────────────────────────────────────────┐
│         Telegram Bot (python-telegram-bot)        │
├─────────────────────────────────────────┤
│                                                   │
│  [음성 입력]          [텍스트 입력]                  │
│      │                     │                      │
│      ▼                     ▼                      │
│  ┌────────┐         ┌────────────┐                │
│  │ Whisper │         │ langdetect │                │
│  │  STT   │         │ 언어 감지   │                │
│  └───┬────┘         └─────┬──────┘                │
│      │                    │                       │
│      └────────┬───────────┘                       │
│               ▼                                   │
│      ┌────────────────┐                           │
│      │ Google Translate│                           │
│      │   번역 엔진     │                           │
│      └───────┬────────┘                           │
│              ▼                                    │
│      ┌────────────────┐                           │
│      │  ElevenLabs    │                           │
│      │   TTS 엔진     │                           │
│      └───────┬────────┘                           │
│              ▼                                    │
│    번역 텍스트 + 음성 응답                           │
└─────────────────────────────────────────┘
    │
    ▼
사용자 (텔레그램)
```

## 3. 디렉토리 구조

```
2026-03-09 translatorbot/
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
│   └── commands.py         # /start, /lang, /help
├── services/               # 핵심 서비스
│   ├── __init__.py
│   ├── stt.py              # Whisper STT
│   ├── translator.py       # Google Translate
│   └── tts.py              # ElevenLabs TTS
├── utils/                  # 유틸리티
│   ├── __init__.py
│   └── state.py            # 유저별 언어 설정 저장
└── logs/                   # 로그 디렉토리
```

## 4. 처리 흐름

### 4-1. 음성 메시지 흐름
```
1. 사용자가 음성 메시지 전송
2. 텔레그램에서 ogg 파일 다운로드
3. ffmpeg로 wav 변환 (16kHz, mono)
4. Whisper STT → 텍스트 + 언어 감지 (ko/th/vi)
5. 번역 방향 결정:
   - 태국어/베트남어 감지 → 한국어로 번역
   - 한국어 감지 → 유저 설정 언어로 번역 (기본 태국어)
6. Google Translate로 번역
7. 번역 텍스트를 텍스트 메시지로 전송
8. ElevenLabs TTS로 음성 생성 (MP3)
9. 음성 메시지로 전송
```

### 4-2. 텍스트 메시지 흐름
```
1. 사용자가 텍스트 메시지 전송
2. langdetect로 언어 감지
3. 번역 방향 결정 (위와 동일)
4. Google Translate로 번역
5. 번역 텍스트 + TTS 음성 응답
```

## 5. 필요 API 키 및 설정

| 서비스 | 필요 항목 | 비용 | 비고 |
|--------|----------|------|------|
| Telegram | Bot Token | 무료 | @BotFather에서 생성 |
| ElevenLabs | API Key + Voice ID 3개 | 유료 ($5/월~) | 한/태/베 각각 Voice ID 필요 |
| Google Translate | 없음 (googletrans) | 무료 | API 키 불필요 |
| Whisper | 없음 (로컬) | 무료 | M4 Max에서 로컬 실행 |

### ElevenLabs Voice ID 설정 방법
1. https://elevenlabs.io 로그인
2. Voices → Voice Library에서 각 언어 음성 선택 (또는 직접 클론)
3. 선택한 Voice의 ID 복사
4. `.env` 파일에 입력:
   ```
   ELEVENLABS_VOICE_KO=pNInz6obpgDQGcFmaJgB   # 예시
   ELEVENLABS_VOICE_TH=...
   ELEVENLABS_VOICE_VI=...
   ```

## 6. 설치 및 실행 절차

### Step 1: 환경 설치
```bash
cd "/Users/jangs/Documents/멜로니_프로그램/2026-03-09 translatorbot"
bash setup.sh
```

### Step 2: .env 파일 설정
```bash
cp .env.example .env
nano .env
# → TELEGRAM_TOKEN, ELEVENLABS_API_KEY, VOICE_ID 3개 입력
```

### Step 3: 테스트 실행
```bash
python3 main.py
```

### Step 4: Mac Studio 자동 시작 등록
```bash
cp com.translatorbot.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.translatorbot.plist
```

## 7. 봇 명령어

| 명령어 | 기능 |
|--------|------|
| `/start` | 봇 시작 & 안내 메시지 |
| `/lang` | 번역 방향 설정 (한→태 / 한→베 선택) |
| `/help` | 도움말 |

## 8. 기술 선택 근거

### Google Translate (googletrans) vs DeepL
- **DeepL은 태국어를 지원하지 않음** → Google Translate로 교체
- googletrans는 API 키 불필요 (무료)
- 태국어/베트남어/한국어 모두 지원

### Whisper large-v3 (로컬)
- M4 Max에서 충분한 성능 (로컬 실행 → 비용 0)
- 태국어/베트남어/한국어 자동 감지 지원
- fp16=False 설정 (Apple Silicon MPS 호환)

### ElevenLabs TTS
- eleven_multilingual_v2 모델: 한/태/베 모두 지원
- 자연스러운 음성 품질
- Voice ID별 언어에 맞는 음성 선택 가능

## 9. 비용 추정 (월간)

| 항목 | 비용 | 비고 |
|------|------|------|
| Telegram | $0 | 무료 |
| Google Translate | $0 | googletrans (비공식, 무료) |
| Whisper | $0 | 로컬 실행 |
| ElevenLabs | $5~$22/월 | Starter: 30,000자/월, Creator: 100,000자/월 |
| **합계** | **$5~$22/월** | TTS 사용량에 따라 변동 |

## 10. 향후 확장 가능 사항

- [ ] googletrans 불안정 시 → Google Cloud Translation API (유료) 전환
- [ ] 그룹 채팅 지원 (reply 기반 번역)
- [ ] 음성 클론 (ElevenLabs Voice Cloning)으로 자연스러운 음성
- [ ] 대화 기록 저장 및 검색 기능
- [ ] 번역 품질 피드백 버튼
