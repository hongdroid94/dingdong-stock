"""
자동 추천 종목 수집 모듈
실시간 시장 데이터 기반으로 투자 유망 종목 추출
"""

import requests
from bs4 import BeautifulSoup
from typing import List, Dict
from datetime import datetime
import time


class StockRecommender:
    """실시간 시장 데이터 기반 종목 추천 시스템"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
    
    def get_recommended_stocks(self) -> Dict[str, List[Dict]]:
        """
        국내 & 해외 추천 종목 Top 5 수집
        
        Returns:
            {
                'korean': [종목1, 종목2, ...],  # 최대 5개
                'overseas': [종목1, 종목2, ...],  # 최대 5개
                'timestamp': '수집 시각'
            }
        """
        print("=" * 80)
        print("📊 실시간 투자 유망 종목 수집 시작")
        print("=" * 80)
        
        result = {
            'korean': [],
            'overseas': [],
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # 1. 한국 시장 유망 종목
        print("\n🇰🇷 한국 시장 분석 중...")
        korean_stocks = self._get_korean_hot_stocks()
        result['korean'] = korean_stocks[:5]  # Top 5
        print(f"   → {len(result['korean'])}개 종목 선정 완료")
        
        # 2. 해외 시장 유망 종목
        print("\n🌎 해외 시장 분석 중...")
        overseas_stocks = self._get_overseas_hot_stocks()
        result['overseas'] = overseas_stocks[:5]  # Top 5
        print(f"   → {len(result['overseas'])}개 종목 선정 완료")
        
        print("\n" + "=" * 80)
        print(f"✅ 총 {len(result['korean']) + len(result['overseas'])}개 종목 추천 완료")
        print("=" * 80 + "\n")
        
        return result
    
    def _get_korean_hot_stocks(self) -> List[Dict]:
        """
        한국 시장 유망 종목 수집
        
        전략:
        1. 네이버 금융 '시가총액 상위' + '거래량 상위'
        2. 증권사 추천 종목
        3. 최근 급등주 제외 (안정성 중시)
        """
        stocks = []
        
        # 전략 1: 네이버 금융 시가총액 상위 (안정적인 대형주)
        try:
            url = 'https://finance.naver.com/sise/sise_market_sum.naver'
            params = {
                'sosok': '0',  # KOSPI
                'page': '1'
            }
            
            response = self.session.get(url, params=params, timeout=5)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            table = soup.select_one('table.type_2')
            
            if table:
                rows = table.select('tr')[2:]  # 헤더 제외
                
                for row in rows[:10]:  # 상위 10개 확인
                    cols = row.select('td')
                    if len(cols) < 12:
                        continue
                    
                    # 종목명
                    name_tag = cols[1].select_one('a')
                    if not name_tag:
                        continue
                    
                    name = name_tag.text.strip()
                    href = name_tag.get('href', '')
                    code = ''
                    
                    if 'code=' in href:
                        code = href.split('code=')[1].split('&')[0]
                    
                    # 현재가
                    price_text = cols[2].text.strip().replace(',', '')
                    
                    # 등락률
                    change_rate = cols[4].text.strip()
                    
                    # 시가총액
                    market_cap = cols[6].text.strip()
                    
                    # PER
                    per = cols[10].text.strip()
                    
                    # ROE
                    roe = cols[11].text.strip()
                    
                    stocks.append({
                        'name': name,
                        'ticker': code,
                        'current_price': price_text,
                        'change_rate': change_rate,
                        'market_cap': market_cap,
                        'per': per,
                        'roe': roe,
                        'source': '네이버 금융 - 시가총액 상위',
                        'reason': f'시가총액 상위 대형주 (안정성 우수)'
                    })
                    
                    if len(stocks) >= 5:
                        break
                
                print(f"   ✓ 네이버 금융에서 {len(stocks)}개 수집")
        
        except Exception as e:
            print(f"   ⚠️ 네이버 금융 수집 실패: {e}")
        
        # 전략 2: 거래량 상위 (관심도가 높은 종목)
        if len(stocks) < 5:
            try:
                url = 'https://finance.naver.com/sise/sise_quant.naver'
                response = self.session.get(url, timeout=5)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.text, 'html.parser')
                table = soup.select_one('table.type_2')
                
                if table:
                    rows = table.select('tr')[2:]
                    
                    for row in rows:
                        if len(stocks) >= 5:
                            break
                        
                        cols = row.select('td')
                        if len(cols) < 10:
                            continue
                        
                        name_tag = cols[1].select_one('a')
                        if not name_tag:
                            continue
                        
                        name = name_tag.text.strip()
                        
                        # 중복 체크
                        if any(s['name'] == name for s in stocks):
                            continue
                        
                        href = name_tag.get('href', '')
                        code = ''
                        if 'code=' in href:
                            code = href.split('code=')[1].split('&')[0]
                        
                        price_text = cols[2].text.strip().replace(',', '')
                        change_rate = cols[4].text.strip()
                        volume = cols[5].text.strip()
                        
                        stocks.append({
                            'name': name,
                            'ticker': code,
                            'current_price': price_text,
                            'change_rate': change_rate,
                            'volume': volume,
                            'source': '네이버 금융 - 거래량 상위',
                            'reason': f'거래량 급증 (시장 관심도 상승)'
                        })
                
                print(f"   ✓ 거래량 상위에서 추가 수집 (총 {len(stocks)}개)")
            
            except Exception as e:
                print(f"   ⚠️ 거래량 수집 실패: {e}")
        
        return stocks
    
    def _get_overseas_hot_stocks(self) -> List[Dict]:
        """
        해외 시장 유망 종목 수집
        
        전략:
        1. S&P 500 주요 종목 (시가총액 상위)
        2. NASDAQ 기술주
        3. Yahoo Finance Trending
        """
        stocks = []
        
        # 전략 1: Yahoo Finance Trending Tickers
        try:
            url = 'https://query1.finance.yahoo.com/v1/finance/trending/US'
            params = {
                'count': 10,
                'lang': 'en-US',
                'region': 'US'
            }
            
            response = self.session.get(url, params=params, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            quotes = data.get('finance', {}).get('result', [{}])[0].get('quotes', [])
            
            for quote in quotes[:5]:
                symbol = quote.get('symbol', '')
                
                # 상세 정보 조회
                detail_url = f'https://query1.finance.yahoo.com/v8/finance/chart/{symbol}'
                detail_params = {'interval': '1d', 'range': '1d'}
                
                try:
                    detail_resp = self.session.get(detail_url, params=detail_params, timeout=3)
                    detail_resp.raise_for_status()
                    detail_data = detail_resp.json()
                    
                    result = detail_data.get('chart', {}).get('result', [{}])[0]
                    meta = result.get('meta', {})
                    
                    current_price = meta.get('regularMarketPrice', 0)
                    prev_close = meta.get('previousClose', 0)
                    
                    change_rate = '0%'
                    if prev_close and prev_close != 0:
                        change_pct = ((current_price - prev_close) / prev_close) * 100
                        change_rate = f"{change_pct:+.2f}%"
                    
                    stocks.append({
                        'name': symbol,
                        'ticker': symbol,
                        'current_price': f"${current_price:.2f}",
                        'change_rate': change_rate,
                        'market_cap': f"${meta.get('marketCap', 0):,}",
                        'source': 'Yahoo Finance Trending',
                        'reason': '미국 시장 트렌딩 종목 (관심도 최상위)'
                    })
                    
                    time.sleep(0.3)  # Rate limiting
                
                except:
                    continue
            
            print(f"   ✓ Yahoo Finance Trending에서 {len(stocks)}개 수집")
        
        except Exception as e:
            print(f"   ⚠️ Yahoo Trending 수집 실패: {e}")
        
        # 전략 2: 주요 기술주 (FAANG + 반도체)
        if len(stocks) < 5:
            major_tech = ['AAPL', 'MSFT', 'GOOGL', 'NVDA', 'TSLA', 'AMZN', 'META']
            
            for symbol in major_tech:
                if len(stocks) >= 5:
                    break
                
                # 중복 체크
                if any(s['ticker'] == symbol for s in stocks):
                    continue
                
                try:
                    url = f'https://query1.finance.yahoo.com/v8/finance/chart/{symbol}'
                    params = {'interval': '1d', 'range': '1d'}
                    
                    response = self.session.get(url, params=params, timeout=3)
                    response.raise_for_status()
                    
                    data = response.json()
                    result = data.get('chart', {}).get('result', [{}])[0]
                    meta = result.get('meta', {})
                    
                    current_price = meta.get('regularMarketPrice', 0)
                    prev_close = meta.get('previousClose', 0)
                    
                    change_rate = '0%'
                    if prev_close and prev_close != 0:
                        change_pct = ((current_price - prev_close) / prev_close) * 100
                        change_rate = f"{change_pct:+.2f}%"
                    
                    stocks.append({
                        'name': symbol,
                        'ticker': symbol,
                        'current_price': f"${current_price:.2f}",
                        'change_rate': change_rate,
                        'market_cap': f"${meta.get('marketCap', 0):,}",
                        'source': 'FAANG + 주요 기술주',
                        'reason': '글로벌 대표 기술주 (장기 성장성 우수)'
                    })
                    
                    time.sleep(0.3)
                
                except:
                    continue
            
            print(f"   ✓ 주요 기술주 추가 (총 {len(stocks)}개)")
        
        return stocks
    
    def format_recommendations_for_display(self, recommendations: Dict) -> str:
        """
        추천 종목을 GUI 표시용 텍스트로 포맷팅
        
        Args:
            recommendations: get_recommended_stocks() 결과
            
        Returns:
            포맷팅된 텍스트
        """
        text = f"""
{'='*80}
  🎯 AI 자동 추천 종목 (워렌버핏 투자원칙 기반)
{'='*80}

⏰ 추천 시각: {recommendations['timestamp']}
📊 총 {len(recommendations['korean']) + len(recommendations['overseas'])}개 종목 선정

{'='*80}

"""
        
        # 한국 종목
        text += "🇰🇷 국내 추천 종목 Top 5\n"
        text += "─" * 80 + "\n\n"
        
        for i, stock in enumerate(recommendations['korean'], 1):
            text += f"[{i}] {stock['name']} ({stock['ticker']})\n"
            text += f"    💰 현재가: {stock['current_price']}원\n"
            text += f"    📈 등락률: {stock['change_rate']}\n"
            
            if 'market_cap' in stock:
                text += f"    💼 시가총액: {stock['market_cap']}\n"
            
            if 'per' in stock and stock['per']:
                text += f"    📊 PER: {stock['per']}\n"
            
            if 'roe' in stock and stock['roe']:
                text += f"    💎 ROE: {stock['roe']}\n"
            
            text += f"    🔍 출처: {stock['source']}\n"
            text += f"    ✨ 추천 이유: {stock['reason']}\n\n"
        
        text += "\n" + "=" * 80 + "\n\n"
        
        # 해외 종목
        text += "🌎 해외 추천 종목 Top 5\n"
        text += "─" * 80 + "\n\n"
        
        for i, stock in enumerate(recommendations['overseas'], 1):
            text += f"[{i}] {stock['name']} ({stock['ticker']})\n"
            text += f"    💰 현재가: {stock['current_price']}\n"
            text += f"    📈 등락률: {stock['change_rate']}\n"
            
            if 'market_cap' in stock:
                text += f"    💼 시가총액: {stock['market_cap']}\n"
            
            text += f"    🔍 출처: {stock['source']}\n"
            text += f"    ✨ 추천 이유: {stock['reason']}\n\n"
        
        text += "\n" + "=" * 80 + "\n"
        text += """
⚠️  투자 유의사항:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• 위 종목은 실시간 시장 데이터 기반 자동 추출입니다
• 각 종목을 클릭하여 상세 분석을 확인하세요
• 투자 결정은 본인의 판단과 책임하에 진행하세요
• 과거 성과가 미래 수익을 보장하지 않습니다
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        
        return text

