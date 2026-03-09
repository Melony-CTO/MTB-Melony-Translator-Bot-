# 실시간 통역봇 (TranslatorBot) 프로젝트 계획서 v3.1
> v3 대비 변경: 4AI 피드백2 반영 (그룹 스팸 필터 + 무한루프 방지)
> 작성일: 2026-03-10
> 용도: 태국/베트남 여행 통역 (5일, 3명) + 범용 다국어 통역

---

## 1. 프로젝트 개요

| 항목 | 내용 |
|------|------|
| 목적 | 한국어 ↔ 태국어/베트남어/영어/일본어 실시간 통역 텔레그램 봇 |
| 서버 | Mac Studio (M4 Max, 64GB) — 상시 가동 |
| 메신저 | Telegram Bot API |
| STT | **faster-whisper (turbo 모델, 로컬)** |
| 번역 | **deep-translator (Google 백엔드)** |
| TTS | **Edge-TTS (무료, 무제한)** |
| 언어 | Python 3.11+ |
| 지원 언어 | 🇰🇷 한국어 / 🇹🇭 태국어 / 🇻🇳 베트남어 / 🇺🇸 영어 / 🇯🇵 일본어 |
| 월 비용 | **$0 (완전 무료)** |

---

## 2. v2 → v3.1 변경사항 요약

| # | v2 | v3 | v3.1 (피드백2) | 변경 이유 |
|---|----|----|---------------|----------|
| 1 | 한/태/베 3개 언어 | **한/태/베/영/일 5개 언어** | - | 범용성 확장 |
| 2 | 그룹 채팅 미구현 | **그룹 채팅 양방향 자동번역** | - | 실시간 다국어 대화 |
| 3 | BotFather 설정 없음 | **Group Privacy OFF 가이드** | - | 그룹 메시지 수신 필수 |
| 4 | /lang: 태/베 2개 | **/lang: 태/베/영/일 4개** | - | 언어 선택지 확장 |
| 5 | 필터 없음 | - | **짧은 텍스트/이모지 필터** | 그룹 스팸 방지 (4AI 공통) |
| 6 | 루프 방지 없음 | - | **봇 자기 메시지 무시** | 그룹 무한루프 방지 |

---

## 3. 지원 언어 상세

| 언어 | 코드 | 번역 방향 | Edge-TTS 음성 | Whisper 지원 |
|------|------|----------|--------------|-------------|
| 🇰🇷 한국어 | `ko` | → 설정 언어 | ko-KR-HyunsuMultilingualNeural | ✅ |
| 🇹🇭 태국어 | `th` | → 한국어 | th-TH-PremwadeeNeural | ✅ |
| 🇻🇳 베트남어 | `vi` | → 한국어 | vi-VN-HoaiMyNeural | ✅ |
| 🇺🇸 영어 | `en` | → 한국어 | en-US-AriaNeural | ✅ |
| 🇯🇵 일본어 | `ja` | → 한국어 | ja-JP-NanamiNeural | ✅ |

**번역 규칙:**
- 외국어(태/베/영/일) 입력 → 항상 한국어로 번역
- 한국어 입력 → `/lang` 설정 언어로 번역 (기본: 태국어)

---

## 4. 시스템 아키텍처

```
사용자 (텔레그램 1:1 또는 그룹)
    │
    ▼
┌───────────────────────────────────────────────┐
│         Telegram Bot (python-telegram-bot)     │
│         Group Privacy OFF 필수                 │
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
│        │ ko/th/vi/en/ja  │                     │
│        └────────┬───────┘                     │
│                 ▼                             │
│        ┌────────────────┐                     │
│        │   Edge-TTS     │                     │
│        │ (무료, 무제한)  │                     │
│        │ 5개 언어 음성   │                     │
│        └────────┬───────┘                     │
│                 ▼                             │
│     번역 텍스트 + 음성 응답                     │
└───────────────────────────────────────────────┘
    │
    ▼
사용자 (텔레그램)
```

---

## 5. 디렉토리 구조

```
translatorbot/
├── main.py                 # 진입점 (봇 시작)
├── config.py               # 환경변수 & 설정 (5개 언어)
├── requirements.txt        # Python 의존성
├── .env                    # API 키 (비공개)
├── .env.example            # API 키 템플릿
├── setup.sh                # 최초 설치 스크립트
├── com.translatorbot.plist # macOS 자동 시작 (launchd)
├── PROJECT_PLAN_v3.md      # 이 문서
├── handlers/               # 텔레그램 메시지 핸들러
│   ├── __init__.py
│   ├── voice.py            # 음성 메시지 처리 (1:1 + 그룹)
│   ├── text.py             # 텍스트 메시지 처리 (1:1 + 그룹)
│   └── commands.py         # /start, /lang, /tts, /help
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

## 6. 처리 흐름

### 6-1. 음성 메시지 흐름

```
1. 사용자가 음성 메시지 전송 (1:1 또는 그룹)
2. "음성 인식 중..." 상태 메시지
3. 텔레그램에서 ogg 파일 다운로드
4. ffmpeg로 wav 변환 (16kHz, mono)
5. faster-whisper turbo → 텍스트 + 언어 감지 (ko/th/vi/en/ja)
   └─ 빈 결과 시: "음성을 인식하지 못했습니다" 안내
6. 번역 방향 결정:
   - 외국어(th/vi/en/ja) 감지 → 한국어로 번역
   - 한국어 감지 → 유저 설정 언어로 번역 (기본 태국어)
7. deep-translator로 번역
8. 번역 텍스트를 텍스트 메시지로 전송
9. TTS 활성화 상태이면:
   a. Edge-TTS → MP3 생성
   b. 음성 메시지로 전송
```

### 6-2. 텍스트 메시지 흐름

```
1. 사용자가 텍스트 메시지 전송 (1:1 또는 그룹)
1-a. 봇 자기 메시지인지 확인 → 자기 메시지면 무시 (무한루프 방지)
1-b. 3글자 미만 또는 이모지만 있는 메시지 → 스킵 (스팸 방지)
2. langdetect로 언어 감지 → 정규화
3. 지원 언어(ko/th/vi/en/ja) 아니면 한국어로 가정
4. 번역 방향 결정 (위와 동일)
5. deep-translator로 번역
6. 번역 텍스트 + TTS 음성 응답 (활성화 시)
```

### 6-3. 그룹 채팅 흐름

```
[그룹: 한국인 + 태국인 + 봇]

한국인: "오늘 저녁 뭐 먹을까?"
  봇 → 🌐 [태국어] วันนี้จะกินอะไรดี? + 🔊 음성

태국인: "ไปกินส้มตำกันเถอะ"
  봇 → 🌐 [한국어] 솜땀 먹으러 가자 + 🔊 음성

한국인: "ㅋㅋ"        → 스킵 (3글자 미만)
한국인: "👍🔥"       → 스킵 (이모지만)
봇 메시지             → 스킵 (자기 메시지 무시)

※ 각 메시지에 reply 형태로 번역 결과 전송
※ 봇 자신의 메시지는 무시 (무한 루프 방지)
※ 짧은 텍스트/이모지는 자동 스킵 (스팸 방지)
```

---

## 7. 봇 명령어

| 명령어 | 기능 |
|--------|------|
| `/start` | 봇 시작 & 안내 메시지 |
| `/lang` | 번역 방향 설정 (🇹🇭태 / 🇻🇳베 / 🇺🇸영 / 🇯🇵일 선택) |
| `/tts` | TTS 음성 응답 on/off 토글 (기본: on) |
| `/help` | 도움말 |

---

## 8. BotFather 그룹 채팅 설정 가이드

봇이 그룹 채팅에서 모든 메시지를 읽으려면 **Group Privacy를 OFF**로 설정해야 합니다.

### 설정 방법

```
1. 텔레그램에서 @BotFather 에게 메시지

2. /mybots 입력

3. 설정할 봇 선택 (예: @YourTranslatorBot)

4. "Bot Settings" 클릭

5. "Group Privacy" 클릭

6. 현재 상태 확인:
   "Privacy mode is enabled for YourTranslatorBot"
   → 이 상태면 봇이 그룹에서 / 명령어만 볼 수 있음

7. "Turn off" 클릭

8. 확인 메시지:
   "Privacy mode is disabled for YourTranslatorBot"
   ✅ 이제 봇이 그룹의 모든 메시지를 읽을 수 있음
```

### 주의사항

- **Group Privacy OFF** 설정 후 봇을 그룹에서 제거했다가 다시 추가해야 적용됨
- 이미 그룹에 있는 봇은 설정 변경만으로는 반영 안 됨 → 재초대 필요
- Privacy OFF = 그룹 내 모든 텍스트 메시지를 봇이 수신
- 봇은 자신이 보낸 메시지는 처리하지 않음 (무한 루프 방지)

### 그룹에 봇 추가하기

```
1. 텔레그램 그룹 열기
2. 그룹 설정 → 멤버 추가
3. 봇 이름 검색 → 추가
4. (선택) 봇을 관리자로 지정하면 메시지 삭제 등 추가 권한 부여 가능
```

---

## 9. 필요 API 키 및 설정

| 서비스 | 필요 항목 | 비용 | 비고 |
|--------|----------|------|------|
| Telegram | Bot Token | 무료 | @BotFather에서 생성 |
| Edge-TTS | 없음 | 무료 | API 키 불필요, 무제한 |
| deep-translator | 없음 | 무료 | API 키 불필요 |
| faster-whisper | 없음 (로컬) | 무료 | M4 Max에서 로컬 실행 |

**API 키가 필요한 서비스: Telegram Bot Token 1개뿐!**

---

## 10. 기술 선택 근거

### Edge-TTS 음성 매핑

| 언어 | 음성 ID | 성별 | 특징 |
|------|---------|------|------|
| 🇰🇷 한국어 | ko-KR-HyunsuMultilingualNeural | 남성 | 다국어 지원, 자연스러운 억양 |
| 🇹🇭 태국어 | th-TH-PremwadeeNeural | 여성 | 명확한 발음 |
| 🇻🇳 베트남어 | vi-VN-HoaiMyNeural | 여성 | 자연스러운 톤 |
| 🇺🇸 영어 | en-US-AriaNeural | 여성 | 미국식 영어, 자연스러운 발화 |
| 🇯🇵 일본어 | ja-JP-NanamiNeural | 여성 | 표준 일본어 발음 |

### deep-translator vs googletrans

| | googletrans (v1) | deep-translator (v2+) |
|---|---|---|
| API 유형 | 비공식 (역공학) | 안정적 래퍼 |
| IP 차단 위험 | **높음** | 낮음 |
| 5개 언어 지원 | 지원 | 지원 |
| API 키 | 불필요 | 불필요 |

### faster-whisper turbo vs openai-whisper large-v3

| | large-v3 (v1) | turbo (v2+) |
|---|---|---|
| 정확도 | 최고 | 준수 (실사용 충분) |
| 10초 음성 처리 | 3~5초 | **1~2초** |
| 5개 언어 STT | 지원 | 지원 |
| 라이브러리 | openai-whisper | **faster-whisper** (CTranslate2) |

---

## 11. 에러 핸들링 전략

| 서비스 | 에러 상황 | 대응 |
|--------|----------|------|
| **STT** | 음성 인식 실패 / 빈 결과 | "음성을 인식하지 못했습니다" 안내 |
| **STT** | 지원 외 언어 감지 | 한국어로 가정 후 번역 시도 |
| **번역** | deep-translator 타임아웃 | "번역 서비스가 불안정합니다" 안내 |
| **TTS** | Edge-TTS 서버 오류 | 텍스트만 전송 (TTS 없이 동작) |
| **그룹** | 봇 자기 메시지 수신 | `bot.id` 체크 → 즉시 무시 (무한루프 방지) |
| **그룹** | 짧은 텍스트 / 이모지 | 3글자 미만 또는 이모지만 → 번역 스킵 |
| **공통** | 예상치 못한 에러 | 로깅 + "오류가 발생했습니다" 안내 |

핵심 원칙: **번역 텍스트는 항상 전달. TTS는 실패해도 봇은 멈추지 않음.**

---

## 12. 비용 추정 (월간)

| 항목 | 비용 | 비고 |
|------|------|------|
| Telegram | $0 | 무료 |
| deep-translator | $0 | 무료 (API 키 불필요) |
| faster-whisper | $0 | 로컬 실행 |
| Edge-TTS | $0 | 무료, 무제한 |
| **합계** | **$0/월** | **완전 무료** |

> 여행 5일 × 3명 × 5개 언어 × 무제한 = **$0**

---

## 13. 설치 및 실행 절차

### Step 1: BotFather 설정
```
1. @BotFather → /newbot → 봇 생성 → Token 복사
2. @BotFather → /mybots → 봇 선택
3. Bot Settings → Group Privacy → Turn off
```

### Step 2: 환경 설치
```bash
cd "/Users/jangs/Documents/멜로니_프로그램/2026-03-09 translatorbot"
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Step 3: .env 파일 설정
```bash
cp .env.example .env
nano .env
# → TELEGRAM_TOKEN 입력 (그 외 설정 불필요)
```

### Step 4: 테스트 실행
```bash
python3 main.py
```

### Step 5: 그룹 채팅 테스트
```
1. 텔레그램에서 그룹 생성
2. 봇을 그룹에 초대
3. 한국어 메시지 전송 → 설정 언어로 번역 확인
4. 외국어 메시지 전송 → 한국어로 번역 확인
```

### Step 6: Mac Studio 자동 시작 등록
```bash
cp com.translatorbot.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.translatorbot.plist
```

---

## 14. 향후 확장 가능 사항

- [ ] 중국어(zh) 추가
- [ ] 인도네시아어(id) 추가
- [ ] 번역 품질 피드백 버튼 (👍/👎)
- [ ] 대화 기록 저장 및 검색 기능
- [ ] Whisper streaming STT (말하는 중 번역)
- [ ] 로컬 TTS 대체 (Coqui TTS) — 오프라인 동작
- [ ] Google Cloud Translation API 전환 (무료 한도 초과 시)

---

## 15. 버전 히스토리

| 버전 | 날짜 | 주요 변경 |
|------|------|----------|
| v1 | 2026-03-09 | 초기 설계 (googletrans + openai-whisper + ElevenLabs) |
| v2 | 2026-03-10 | 4AI 피드백1 반영 (deep-translator + faster-whisper + Edge-TTS + SQLite) |
| v3 | 2026-03-10 | 영어/일본어 추가, 그룹 채팅 구현, BotFather 가이드 |
| **v3.1** | **2026-03-10** | **4AI 피드백2 반영 (그룹 스팸 필터 + 무한루프 방지)** |

---

## 16. v1~v3 피드백 반영 기록

| 출처 | 피드백 | 반영 |
|------|--------|------|
| 클로드+GPT+제미나이+그록 | googletrans → 안정적 대안 | ✅ v2: deep-translator |
| 클로드+GPT+그록 | Whisper 모델 속도 이슈 | ✅ v2: faster-whisper turbo |
| 클로드 | state.py SQLite 영속화 | ✅ v2: 반영 |
| GPT+그록 | ElevenLabs 비용 관리 | ✅ v2: Edge-TTS (무료) |
| 클로드+그록 | 에러 핸들링 전략 | ✅ v2: 반영 |
| 제미나이 | faster-whisper 추천 | ✅ v2: 반영 |
| 사용자 | 그룹 채팅 양방향 번역 | ✅ v3: 구현 |
| 사용자 | 영어/일본어 추가 | ✅ v3: 5개 언어 지원 |
| 사용자 | BotFather 설정 가이드 | ✅ v3: 섹션 8 추가 |
| 클로드+GPT+제미나이+그록 | langdetect 짧은 텍스트 오탐 | ✅ v3.1: 3글자 미만 + 이모지 필터 |
| 그록 | 그룹 무한루프 방지 | ✅ v3.1: bot.id 체크 추가 |
| GPT+그록 | 그룹 스팸 문제 | ✅ v3.1: 필터로 해결 |
| 클로드 | faster-whisper device="cpu" | 보류 (M4 Max에서 테스트 후 결정) |
| GPT | Whisper fallback 모델 | 보류 (여행용에 이중 모델 불필요) |
| 그록 | fallback 번역 체인 | 보류 (5일 여행에 과도한 설계) |
| 클로드+그록 | /silent, /voice_only 모드 | 보류 (향후 확장에 추가) |
