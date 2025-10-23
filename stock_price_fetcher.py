"""
주가 정보 수집 모듈
무료 API를 우선 사용하고, 실패 시 웹 스크래핑으로 폴백
"""

import requests
from bs4 import BeautifulSoup
from typing import Dict, Optional
from datetime import datetime
import time


class StockPriceFetcher:
    """주가 정보 수집기 (무료 API + 웹 스크래핑)"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
    
    def fetch_price(self, stock_info: Dict) -> Optional[Dict]:
        """
        주가 정보 수집 (다중 전략)
        
        Args:
            stock_info: 종목 정보 (classify 결과)
            
        Returns:
            주가 정보 딕셔너리 또는 None
        """
        stock_type = stock_info['type']
        ticker = stock_info['ticker']
        name = stock_info['name']
        
        print(f"주가 정보 수집 중: {name} ({ticker})")
        
        # 전략 1: 한국 주식 - 네이버 금융
        if stock_type == 'korean':
            price_data = self._fetch_korean_stock_naver(ticker, name)
            if price_data:
                return price_data
        
        # 전략 2: 해외 주식 - Yahoo Finance (무료)
        if stock_type == 'overseas':
            price_data = self._fetch_overseas_stock_yahoo(ticker)
            if price_data:
                return price_data
        
        # 전략 3: 실패 시 None 반환 (AI가 웹 검색하도록)
        print(f"⚠️  주가 API 조회 실패: {name} - AI 웹 검색으로 대체됩니다")
        return None
    
    def _fetch_korean_stock_naver(self, code: str, name: str) -> Optional[Dict]:
        """네이버 금융에서 한국 주식 정보 수집"""
        try:
            # 네이버 금융 URL
            url = f'https://finance.naver.com/item/main.naver?code={code}'
            response = self.session.get(url, timeout=5)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 현재가
            no_today = soup.select_one('.no_today')
            if not no_today:
                return None
            
            current_price = no_today.select_one('.blind')
            if not current_price:
                return None
            
            current_price_text = current_price.text.strip().replace(',', '')
            
            # 전일 대비
            no_exday = soup.select_one('.no_exday')
            change_text = '0'
            change_rate = '0'
            
            if no_exday:
                change_em = no_exday.select_one('.blind')
                if change_em:
                    change_text = change_em.text.strip().replace(',', '')
                
                change_rate_em = no_exday.select('em span')[1] if len(no_exday.select('em span')) > 1 else None
                if change_rate_em:
                    change_rate = change_rate_em.select_one('.blind').text.strip() if change_rate_em.select_one('.blind') else '0'
            
            # 거래량, 시가총액 등
            today_list = soup.select('.today .blind')
            
            data = {
                '현재가': current_price_text,
                '전일종가': str(int(float(current_price_text)) - int(float(change_text))) if change_text != '0' else current_price_text,
                '등락률': change_rate,
                '거래량': 'N/A',
                '시가총액': 'N/A',
                '52주최고가': 'N/A',
                '52주최저가': 'N/A',
                '정보출처': url,
                '확인시각': datetime.now().strftime('%Y-%m-%d %H:%M')
            }
            
            print(f"✓ 네이버 금융에서 {name} 주가 수집 성공: {current_price_text}원")
            return data
            
        except Exception as e:
            print(f"네이버 금융 조회 실패 ({name}): {e}")
            return None
    
    def _fetch_overseas_stock_yahoo(self, ticker: str) -> Optional[Dict]:
        """Yahoo Finance에서 해외 주식 정보 수집"""
        try:
            # Yahoo Finance API (무료)
            url = f'https://query1.finance.yahoo.com/v8/finance/chart/{ticker}'
            params = {
                'interval': '1d',
                'range': '1d'
            }
            
            response = self.session.get(url, params=params, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            
            if 'chart' not in data or 'result' not in data['chart']:
                return None
            
            result = data['chart']['result'][0]
            meta = result.get('meta', {})
            
            current_price = meta.get('regularMarketPrice')
            prev_close = meta.get('previousClose')
            
            if not current_price:
                return None
            
            # 등락률 계산
            change_rate = '0%'
            if prev_close and prev_close != 0:
                change_pct = ((current_price - prev_close) / prev_close) * 100
                change_rate = f"{change_pct:+.2f}%"
            
            price_data = {
                '현재가': f"${current_price:.2f}",
                '전일종가': f"${prev_close:.2f}" if prev_close else 'N/A',
                '등락률': change_rate,
                '거래량': f"{meta.get('regularMarketVolume', 0):,}",
                '시가총액': f"${meta.get('marketCap', 0):,}" if meta.get('marketCap') else 'N/A',
                '52주최고가': f"${meta.get('fiftyTwoWeekHigh', 0):.2f}" if meta.get('fiftyTwoWeekHigh') else 'N/A',
                '52주최저가': f"${meta.get('fiftyTwoWeekLow', 0):.2f}" if meta.get('fiftyTwoWeekLow') else 'N/A',
                '정보출처': f'https://finance.yahoo.com/quote/{ticker}',
                '확인시각': datetime.now().strftime('%Y-%m-%d %H:%M')
            }
            
            print(f"✓ Yahoo Finance에서 {ticker} 주가 수집 성공: ${current_price:.2f}")
            return price_data
            
        except Exception as e:
            print(f"Yahoo Finance 조회 실패 ({ticker}): {e}")
            return None
    
    def format_price_info_for_prompt(self, price_data: Optional[Dict], stock_info: Dict) -> str:
        """
        주가 정보를 프롬프트용 텍스트로 포맷팅
        
        Args:
            price_data: 주가 데이터 (None 가능)
            stock_info: 종목 정보
            
        Returns:
            프롬프트에 포함할 텍스트
        """
        if price_data:
            # API로 수집 성공
            text = f"""
## ✅ 주가 정보 (API로 확인됨 - 신뢰도 높음)

**종목**: {stock_info['name']} ({stock_info['ticker']})
**현재가**: {price_data['현재가']}
**전일종가**: {price_data['전일종가']}
**등락률**: {price_data['등락률']}
**거래량**: {price_data['거래량']}
**시가총액**: {price_data['시가총액']}
**52주 최고가**: {price_data['52주최고가']}
**52주 최저가**: {price_data['52주최저가']}
**정보 출처**: {price_data['정보출처']}
**확인 시각**: {price_data['확인시각']}

⚠️ 이 주가 정보는 API로 확인된 실제 데이터입니다.
JSON 응답의 "현재가격정보" 필드에 위 데이터를 그대로 사용하세요.
절대 다른 값으로 변경하거나 추정하지 마세요!
"""
        else:
            # API 실패 - AI 웹 검색 유도
            text = f"""
## ⚠️ 주가 정보 (API 조회 실패 - 웹 검색 필수!)

**종목**: {stock_info['name']} ({stock_info['ticker']})

🔴 **중요: 주가 API 조회에 실패했습니다. 반드시 웹 검색을 실행하세요!**

**필수 검색 쿼리:**
- "{stock_info['name']} 주가 실시간" (한국 종목)
- "{stock_info['ticker']} stock price today" (해외 종목)
- "{stock_info['name']} 현재가" (한국 종목)
- "{stock_info['ticker']} current price" (해외 종목)

**반드시 웹 검색으로 다음 정보를 확인하세요:**
1. 현재가 (실제 거래 가격)
2. 전일 종가
3. 등락률
4. 거래량
5. 시가총액
6. 52주 최고가/최저가

❌ 절대 금지:
- 추정값 사용 금지
- "정보 없음", "N/A", "추정불가" 답변 금지
- 임의의 숫자 생성 금지

✅ 반드시 웹 검색으로 실제 주가를 확인하고 출처 링크를 포함하세요!
"""
        
        return text

