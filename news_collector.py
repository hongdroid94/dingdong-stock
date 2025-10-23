"""
뉴스 수집 모듈 (GUI용 간소화 버전)
특정 종목의 최신 뉴스를 Google News RSS에서 수집합니다.
"""

import feedparser
import time
from datetime import datetime
from typing import List, Dict


class NewsCollector:
    """뉴스 수집기 (GUI 버전)"""
    
    def __init__(self, date_range_hours: int = 72):
        """
        Args:
            date_range_hours: 수집할 뉴스의 시간 범위 (기본: 72시간)
        """
        self.date_range_hours = date_range_hours
    
    def collect_korean_news(self, keywords: List[str]) -> List[Dict]:
        """
        한국 뉴스 수집
        
        Args:
            keywords: 검색 키워드 리스트
            
        Returns:
            뉴스 아이템 리스트
        """
        news_items = []
        
        for keyword in keywords[:3]:  # 최대 3개 키워드
            try:
                # Google News RSS (한국어)
                url = f'https://news.google.com/rss/search?q={keyword}+주식+when:3d&hl=ko&gl=KR&ceid=KR:ko'
                feed = feedparser.parse(url)
                
                for entry in feed.entries[:10]:
                    news_items.append({
                        'title': entry.title,
                        'link': entry.link,
                        'published': entry.published if hasattr(entry, 'published') else '',
                        'source': 'Korean News',
                        'language': 'ko'
                    })
                
                time.sleep(0.5)  # Rate limiting
            except Exception as e:
                print(f"한국 뉴스 수집 오류 ({keyword}): {e}")
        
        return news_items
    
    def collect_global_news(self, keywords: List[str]) -> List[Dict]:
        """
        해외 뉴스 수집
        
        Args:
            keywords: 검색 키워드 리스트
            
        Returns:
            뉴스 아이템 리스트
        """
        news_items = []
        
        for keyword in keywords[:3]:  # 최대 3개 키워드
            try:
                # Google News RSS (영어)
                url = f'https://news.google.com/rss/search?q={keyword}+stock+when:3d&hl=en-US&gl=US&ceid=US:en'
                feed = feedparser.parse(url)
                
                for entry in feed.entries[:10]:
                    news_items.append({
                        'title': entry.title,
                        'link': entry.link,
                        'published': entry.published if hasattr(entry, 'published') else '',
                        'source': 'Global News',
                        'language': 'en'
                    })
                
                time.sleep(0.5)  # Rate limiting
            except Exception as e:
                print(f"해외 뉴스 수집 오류 ({keyword}): {e}")
        
        return news_items
    
    def collect_all_news(self, tickers: List[str] = None) -> Dict:
        """
        모든 뉴스 수집 (한국 + 해외)
        
        Args:
            tickers: 종목명/티커 리스트
            
        Returns:
            수집된 뉴스 딕셔너리
        """
        keywords = tickers if tickers else []
        
        # 한글이 포함된 키워드와 영문 키워드 분리
        korean_keywords = [k for k in keywords if any('\uac00' <= c <= '\ud7a3' for c in k)]
        english_keywords = [k for k in keywords if k not in korean_keywords]
        
        # 뉴스 수집
        korean_news = []
        global_news = []
        
        if korean_keywords:
            korean_news = self.collect_korean_news(korean_keywords)
        
        if english_keywords:
            global_news = self.collect_global_news(english_keywords)
        
        # 영문 키워드가 없고 한글 키워드만 있으면 한글로 영문 뉴스도 검색
        if not english_keywords and korean_keywords:
            global_news = self.collect_global_news(korean_keywords)
        
        result = {
            'korean_news': korean_news,
            'global_news': global_news,
            'total_count': len(korean_news) + len(global_news),
            'collected_at': datetime.now().isoformat()
        }
        
        return result

