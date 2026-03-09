#!/bin/bash
# setup.sh - 최초 1회 실행

echo "=== 통역봇 환경 설치 ==="

# Homebrew ffmpeg (음성 변환 필수)
brew install ffmpeg

# Python 패키지
pip3 install -r requirements.txt

# .env 파일 생성 안내
if [ ! -f .env ]; then
    cp .env.example .env
    echo ""
    echo "⚠️  .env 파일을 생성했습니다. API 키를 입력해주세요:"
    echo "   nano .env"
fi

# 로그 디렉토리
mkdir -p logs

echo ""
echo "✅ 설치 완료!"
echo ""
echo "=== 다음 단계 ==="
echo "1. .env 파일에 API 키 입력"
echo "2. ElevenLabs 대시보드에서 Voice ID 3개 확인 (한/태/베)"
echo "3. python3 main.py 로 실행 테스트"
echo ""
echo "=== Mac Studio 자동 시작 등록 ==="
echo "cp com.translatorbot.plist ~/Library/LaunchAgents/"
echo "launchctl load ~/Library/LaunchAgents/com.translatorbot.plist"
