"""
종목 분류 모듈
입력받은 종목명이 한국 종목인지 해외 종목인지 판별합니다.
"""

import re
from typing import Dict, Tuple


class StockClassifier:
    """종목 분류기"""
    
    # 한국 주요 종목 매핑 (종목명 -> 종목코드)
    KOREAN_STOCKS = {
        # 대형주
        '삼성전자': '005930',
        '삼성전자우': '005935',
        'SK하이닉스': '000660',
        'LG에너지솔루션': '373220',
        'LG전자': '066570',
        '현대차': '005380',
        '기아': '000270',
        'NAVER': '035420',
        '네이버': '035420',
        '카카오': '035720',
        'KAKAO': '035720',
        '삼성바이오로직스': '207940',
        'LG화학': '051910',
        'SK이노베이션': '096770',
        'POSCO홀딩스': '005490',
        '포스코홀딩스': '005490',
        '현대모비스': '012330',
        '삼성SDI': '006400',
        'KB금융': '105560',
        '신한지주': '055550',
        '셀트리온': '068270',
        
        # 2차전지/배터리
        '삼성SDI': '006400',
        'LG에너지솔루션': '373220',
        '에코프로비엠': '247540',
        '에코프로': '086520',
        '포스코퓨처엠': '003670',
        
        # 반도체
        'SK하이닉스': '000660',
        '삼성전자': '005930',
        'SK스퀘어': '402340',
        
        # 바이오
        '삼성바이오로직스': '207940',
        '셀트리온': '068270',
        '셀트리온헬스케어': '091990',
        '셀트리온제약': '068760',
    }
    
    # 해외 주요 티커
    US_TECH_STOCKS = {
        'AAPL', 'MSFT', 'GOOGL', 'GOOG', 'AMZN', 'NVDA', 'META', 'TSLA',
        'NFLX', 'AMD', 'INTC', 'CRM', 'ORCL', 'ADBE', 'AVGO', 'QCOM',
        'TXN', 'IBM', 'PYPL', 'UBER', 'SQ', 'SHOP', 'SNOW', 'PLTR'
    }
    
    @classmethod
    def classify(cls, ticker_or_name: str) -> Dict:
        """
        종목을 분류합니다.
        
        Args:
            ticker_or_name: 종목명 또는 티커
            
        Returns:
            {
                'type': 'korean' | 'overseas',
                'original_input': 입력값,
                'ticker': 티커/종목코드,
                'name': 종목명,
                'market': 시장명
            }
        """
        ticker_or_name = ticker_or_name.strip()
        
        # 한글이 포함되어 있으면 한국 종목으로 판단
        if cls._contains_korean(ticker_or_name):
            return cls._classify_korean(ticker_or_name)
        
        # 숫자 6자리면 한국 종목코드
        if re.match(r'^\d{6}$', ticker_or_name):
            return {
                'type': 'korean',
                'original_input': ticker_or_name,
                'ticker': ticker_or_name,
                'name': cls._find_korean_name_by_code(ticker_or_name),
                'market': 'KOSPI/KOSDAQ'
            }
        
        # 영문 티커 (해외 종목)
        if re.match(r'^[A-Z]{1,5}$', ticker_or_name.upper()):
            return cls._classify_overseas(ticker_or_name.upper())
        
        # 기본값: 해외 종목으로 처리
        return {
            'type': 'overseas',
            'original_input': ticker_or_name,
            'ticker': ticker_or_name.upper(),
            'name': ticker_or_name,
            'market': 'US/Global'
        }
    
    @staticmethod
    def _contains_korean(text: str) -> bool:
        """한글 포함 여부 확인"""
        return bool(re.search(r'[가-힣]', text))
    
    @classmethod
    def _classify_korean(cls, name: str) -> Dict:
        """한국 종목 분류"""
        # 정확한 매칭
        if name in cls.KOREAN_STOCKS:
            return {
                'type': 'korean',
                'original_input': name,
                'ticker': cls.KOREAN_STOCKS[name],
                'name': name,
                'market': 'KOSPI/KOSDAQ'
            }
        
        # 부분 매칭 (예: "삼성전" -> "삼성전자")
        for stock_name, code in cls.KOREAN_STOCKS.items():
            if name in stock_name or stock_name in name:
                return {
                    'type': 'korean',
                    'original_input': name,
                    'ticker': code,
                    'name': stock_name,
                    'market': 'KOSPI/KOSDAQ'
                }
        
        # 매칭 실패 시 기본 반환
        return {
            'type': 'korean',
            'original_input': name,
            'ticker': 'N/A',
            'name': name,
            'market': 'KOSPI/KOSDAQ'
        }
    
    @classmethod
    def _classify_overseas(cls, ticker: str) -> Dict:
        """해외 종목 분류"""
        market = 'NASDAQ' if ticker in cls.US_TECH_STOCKS else 'NYSE/NASDAQ/Global'
        
        return {
            'type': 'overseas',
            'original_input': ticker,
            'ticker': ticker,
            'name': ticker,
            'market': market
        }
    
    @classmethod
    def _find_korean_name_by_code(cls, code: str) -> str:
        """종목코드로 종목명 찾기"""
        for name, stock_code in cls.KOREAN_STOCKS.items():
            if stock_code == code:
                return name
        return code  # 찾지 못하면 코드 반환

