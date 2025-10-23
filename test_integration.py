#!/usr/bin/env python3
"""
통합 테스트 스크립트
각 모듈이 정상 작동하는지 확인합니다.
"""

import sys
from config import Config
from stock_classifier import StockClassifier


def test_config():
    """설정 테스트"""
    print("=" * 60)
    print("1️⃣  설정 테스트")
    print("-" * 60)
    
    try:
        Config.validate()
        print("✅ Gemini API 키 확인 완료")
        print(f"   모델: {Config.GEMINI_MODEL}")
        print(f"   뉴스 수집 기간: {Config.DEFAULT_DATE_RANGE}시간")
        return True
    except ValueError as e:
        print(f"❌ 설정 오류: {e}")
        return False


def test_stock_classifier():
    """종목 분류기 테스트"""
    print("\n" + "=" * 60)
    print("2️⃣  종목 분류기 테스트")
    print("-" * 60)
    
    test_cases = [
        ("삼성전자", "korean"),
        ("SK하이닉스", "korean"),
        ("005930", "korean"),
        ("NVDA", "overseas"),
        ("AAPL", "overseas"),
        ("TSLA", "overseas"),
    ]
    
    all_passed = True
    for ticker, expected_type in test_cases:
        result = StockClassifier.classify(ticker)
        status = "✅" if result['type'] == expected_type else "❌"
        print(f"{status} {ticker:15} → {result['type']:10} (예상: {expected_type})")
        print(f"   종목명: {result['name']}, 시장: {result['market']}")
        if result['type'] != expected_type:
            all_passed = False
    
    return all_passed


def test_file_existence():
    """필수 파일 존재 확인"""
    print("\n" + "=" * 60)
    print("3️⃣  필수 파일 확인")
    print("-" * 60)
    
    import os
    
    required_files = [
        ('워렌버핏_투자원칙.md', '투자원칙 문서'),
        ('뉴스_리서치_프롬프트_템플릿_A.txt', '프롬프트 템플릿'),
        ('.env', '환경변수 파일'),
        ('config.py', '설정 모듈'),
        ('stock_classifier.py', '종목 분류기'),
        ('warren_buffett_analyzer.py', '워렌버핏 분석기'),
        ('news_collector.py', '뉴스 수집기'),
        ('stock_analyzer_gui.py', 'GUI 메인'),
        ('run_gui.py', 'GUI 실행 파일'),
    ]
    
    all_exist = True
    for filename, description in required_files:
        exists = os.path.exists(filename)
        status = "✅" if exists else "❌"
        print(f"{status} {filename:40} ({description})")
        if not exists:
            all_exist = False
    
    return all_exist


def test_imports():
    """모듈 import 테스트"""
    print("\n" + "=" * 60)
    print("4️⃣  모듈 Import 테스트")
    print("-" * 60)
    
    modules = [
        ('google.generativeai', 'Gemini API'),
        ('feedparser', '뉴스 RSS 파서'),
        ('tkinter', 'GUI 프레임워크'),
        ('json', 'JSON 처리'),
        ('requests', 'HTTP 요청'),
        ('dotenv', '환경변수'),
    ]
    
    all_passed = True
    for module_name, description in modules:
        try:
            if module_name == 'dotenv':
                __import__('dotenv')
            else:
                __import__(module_name)
            print(f"✅ {module_name:30} ({description})")
        except ImportError as e:
            print(f"❌ {module_name:30} ({description}) - {e}")
            all_passed = False
    
    return all_passed


def test_warren_buffett_principles():
    """워렌버핏 투자원칙 로드 테스트"""
    print("\n" + "=" * 60)
    print("5️⃣  워렌버핏 투자원칙 로드 테스트")
    print("-" * 60)
    
    try:
        with open('워렌버핏_투자원칙.md', 'r', encoding='utf-8') as f:
            content = f.read()
            principles_count = content.count('*   **')
            print(f"✅ 투자원칙 문서 로드 성공")
            print(f"   원칙 개수: {principles_count}개")
            print(f"   문서 크기: {len(content)}자")
            return True
    except Exception as e:
        print(f"❌ 투자원칙 로드 실패: {e}")
        return False


def main():
    """메인 테스트 실행"""
    print("\n")
    print("╔" + "═" * 58 + "╗")
    print("║" + " " * 10 + "딩동스톡 - 통합 테스트" + " " * 26 + "║")
    print("╚" + "═" * 58 + "╝")
    print()
    
    results = []
    
    # 1. 설정 테스트
    results.append(("설정", test_config()))
    
    # 2. 종목 분류기
    results.append(("종목 분류기", test_stock_classifier()))
    
    # 3. 파일 존재 확인
    results.append(("필수 파일", test_file_existence()))
    
    # 4. Import 테스트
    results.append(("모듈 Import", test_imports()))
    
    # 5. 워렌버핏 원칙
    results.append(("투자원칙 문서", test_warren_buffett_principles()))
    
    # 결과 요약
    print("\n" + "=" * 60)
    print("📊 테스트 결과 요약")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ 통과" if result else "❌ 실패"
        print(f"{status:10} - {name}")
    
    print("-" * 60)
    print(f"총 {total}개 테스트 중 {passed}개 통과 ({passed/total*100:.0f}%)")
    print("=" * 60)
    
    if passed == total:
        print("\n🎉 모든 테스트 통과! GUI 실행 준비 완료!")
        print("\n실행 명령:")
        print("  $ python run_gui.py")
        return 0
    else:
        print("\n⚠️  일부 테스트 실패. 위 내용을 확인하세요.")
        return 1


if __name__ == '__main__':
    sys.exit(main())

