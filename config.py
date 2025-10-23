"""
설정 관리 모듈
환경변수 로드 및 기본 설정 제공
"""

import os
import sys
from dotenv import load_dotenv
from pathlib import Path

# .env 파일을 여러 위치에서 시도
def load_env_from_multiple_locations():
    """여러 위치에서 .env 파일 로드 시도"""
    
    # 1. 현재 작업 디렉토리
    if load_dotenv(Path.cwd() / '.env'):
        print(f"✓ .env 파일 로드: {Path.cwd() / '.env'}")
        return True
    
    # 2. 스크립트 디렉토리
    script_dir = Path(__file__).parent
    if load_dotenv(script_dir / '.env'):
        print(f"✓ .env 파일 로드: {script_dir / '.env'}")
        return True
    
    # 3. 실행 파일 디렉토리 (PyInstaller 번들용)
    if getattr(sys, 'frozen', False):
        # PyInstaller로 빌드된 경우
        bundle_dir = Path(sys._MEIPASS)
        if load_dotenv(bundle_dir / '.env'):
            print(f"✓ .env 파일 로드: {bundle_dir / '.env'}")
            return True
        
        # 실행 파일 위치
        exe_dir = Path(sys.executable).parent
        if load_dotenv(exe_dir / '.env'):
            print(f"✓ .env 파일 로드: {exe_dir / '.env'}")
            return True
    
    # 4. 홈 디렉토리
    home_env = Path.home() / '.dingdongstock' / '.env'
    if load_dotenv(home_env):
        print(f"✓ .env 파일 로드: {home_env}")
        return True
    
    print("⚠️ .env 파일을 찾을 수 없습니다.")
    print(f"   시도한 위치:")
    print(f"   1. {Path.cwd() / '.env'}")
    print(f"   2. {script_dir / '.env'}")
    if getattr(sys, 'frozen', False):
        print(f"   3. {Path(sys._MEIPASS) / '.env'}")
        print(f"   4. {Path(sys.executable).parent / '.env'}")
    print(f"   5. {Path.home() / '.dingdongstock' / '.env'}")
    
    return False

# .env 파일 로드
load_env_from_multiple_locations()


class Config:
    """애플리케이션 설정"""
    
    # API 키
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
    NEWS_API_KEY = os.getenv('NEWS_API_KEY', '')
    
    # 검색 설정
    DEFAULT_DATE_RANGE = int(os.getenv('DEFAULT_DATE_RANGE', 72))  # 시간 단위
    MIN_KR_SOURCES = int(os.getenv('MIN_KR_SOURCES', 5))
    MIN_EN_SOURCES = int(os.getenv('MIN_EN_SOURCES', 5))
    
    # 뉴스 수집 설정
    KOREAN_NEWS_SITES = [
        'https://www.hankyung.com',
        'https://www.mk.co.kr',
        'https://www.sedaily.com',
        'https://www.edaily.co.kr',
        'https://www.fnnews.com'
    ]
    
    GLOBAL_NEWS_SITES = [
        'https://www.reuters.com',
        'https://www.bloomberg.com',
        'https://www.cnbc.com',
        'https://www.marketwatch.com'
    ]
    
    # Gemini 모델 설정
    GEMINI_MODEL = 'gemini-2.0-flash-exp'
    MAX_TOKENS = 8000
    TEMPERATURE = 0.3  # 사실 기반 분석을 위해 낮게 설정
    
    # 출력 설정
    OUTPUT_FORMAT = 'markdown'  # markdown, json, text
    OUTPUT_DIR = 'output'
    
    @classmethod
    def validate(cls):
        """필수 설정 검증"""
        if not cls.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY가 설정되지 않았습니다. .env 파일을 확인하세요.")
        return True

