#!/bin/bash
# 딩동스톡 개발환경 설정 스크립트

echo "=============================================="
echo "  딩동스톡 개발환경 설정"
echo "=============================================="
echo ""

# 1. 가상환경 생성
echo "📦 1. 가상환경 생성 중..."
python3 -m venv venv
if [ $? -eq 0 ]; then
    echo "   ✓ 가상환경 생성 완료"
else
    echo "   ✗ 가상환경 생성 실패"
    exit 1
fi

# 2. 가상환경 활성화
echo ""
echo "🔌 2. 가상환경 활성화..."
source venv/bin/activate
if [ $? -eq 0 ]; then
    echo "   ✓ 가상환경 활성화 완료"
else
    echo "   ✗ 가상환경 활성화 실패"
    exit 1
fi

# 3. 패키지 설치
echo ""
echo "📥 3. 필수 패키지 설치 중..."
pip install --upgrade pip
pip install -r requirements.txt
if [ $? -eq 0 ]; then
    echo "   ✓ 패키지 설치 완료"
else
    echo "   ✗ 패키지 설치 실패"
    exit 1
fi

# 4. .env 파일 생성
echo ""
echo "⚙️  4. 환경변수 파일 설정..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "   ✓ .env 파일 생성 완료"
    echo "   ⚠️  .env 파일을 열어 GEMINI_API_KEY를 설정해주세요!"
else
    echo "   ℹ️  .env 파일이 이미 존재합니다."
fi

# 5. output 디렉토리 생성
echo ""
echo "📁 5. 출력 디렉토리 생성..."
mkdir -p output
echo "   ✓ output 디렉토리 생성 완료"

# 완료
echo ""
echo "=============================================="
echo "✅ 설정이 완료되었습니다!"
echo "=============================================="
echo ""
echo "다음 단계:"
echo "  1. .env 파일을 열어 GEMINI_API_KEY를 설정하세요"
echo "     → https://makersuite.google.com/app/apikey"
echo ""
echo "  2. 가상환경을 활성화하세요:"
echo "     $ source venv/bin/activate"
echo ""
echo "  3. 프로그램을 실행하세요:"
echo "     $ python main.py"
echo ""
echo "  4. 도움말:"
echo "     $ python main.py --help"
echo ""

