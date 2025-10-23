"""
추천 종목 AI 분석 모듈
워렌버핏 관점으로 추천 종목의 투자 가치 평가
"""

from typing import Dict, List
from warren_buffett_analyzer import WarrenBuffettAnalyzer
from stock_price_fetcher import StockPriceFetcher
from news_collector import NewsCollector
from stock_classifier import StockClassifier


class RecommendationAnalyzer:
    """추천 종목 AI 분석기"""
    
    def __init__(self, api_key: str):
        self.analyzer = WarrenBuffettAnalyzer(api_key)
        self.price_fetcher = StockPriceFetcher()
        self.news_collector = NewsCollector(date_range_hours=72)
    
    def analyze_recommendations(self, recommendations: Dict, callback=None) -> Dict:
        """
        추천 종목들을 AI로 분석
        
        Args:
            recommendations: get_recommended_stocks() 결과
            callback: 진행상황 콜백 함수
            
        Returns:
            {
                'korean': [분석결과1, 분석결과2, ...],
                'overseas': [분석결과1, 분석결과2, ...],
                'summary': '전체 요약'
            }
        """
        result = {
            'korean': [],
            'overseas': [],
            'summary': ''
        }
        
        total_stocks = len(recommendations['korean']) + len(recommendations['overseas'])
        current = 0
        
        # 한국 종목 분석
        import time
        for i, stock in enumerate(recommendations['korean']):
            current += 1
            if callback:
                callback(f"분석 중... ({current}/{total_stocks}) - {stock['name']}")
            
            analysis = self._analyze_single_stock(stock, 'korean')
            result['korean'].append(analysis)
            
            # Rate Limit 방지: 종목 사이 7초 대기 (분당 10회 제한 대응)
            if i < len(recommendations['korean']) - 1 or recommendations['overseas']:
                time.sleep(7)
        
        # 해외 종목 분석
        for i, stock in enumerate(recommendations['overseas']):
            current += 1
            if callback:
                callback(f"분석 중... ({current}/{total_stocks}) - {stock['name']}")
            
            analysis = self._analyze_single_stock(stock, 'overseas')
            result['overseas'].append(analysis)
            
            # Rate Limit 방지: 종목 사이 7초 대기
            if i < len(recommendations['overseas']) - 1:
                time.sleep(7)
        
        # 전체 요약 생성
        result['summary'] = self._generate_summary(result)
        
        return result
    
    def _analyze_single_stock(self, stock: Dict, stock_type: str) -> Dict:
        """
        개별 종목 분석
        
        Args:
            stock: 종목 정보
            stock_type: 'korean' 또는 'overseas'
            
        Returns:
            간략 분석 결과
        """
        try:
            # 종목 정보 구성
            stock_info = {
                'name': stock['name'],
                'ticker': stock['ticker'],
                'type': stock_type,
                'market': 'KOSPI/KOSDAQ' if stock_type == 'korean' else 'US Market'
            }
            
            # 주가 정보 수집
            price_data = self.price_fetcher.fetch_price(stock_info)
            
            # 뉴스 수집 (간략하게 최근 5개만)
            news_data = self.news_collector.collect_all_news(
                tickers=[stock['name'], stock['ticker']]
            )
            
            # 뉴스 포맷팅 (한국 + 해외 합쳐서 최근 5개)
            all_news = news_data.get('korean_news', []) + news_data.get('global_news', [])
            news_text = self._format_news(all_news[:5])  # 최근 5개만
            
            # AI 분석 (간략 버전 프롬프트)
            prompt = self._build_brief_analysis_prompt(stock_info, price_data, news_text)
            
            # Gemini API 직접 호출 (Rate Limit 대응)
            import time
            max_retries = 3
            retry_count = 0
            result_text = "{}"
            
            while retry_count < max_retries:
                try:
                    response = self.analyzer.model.generate_content(
                        prompt,
                        generation_config={
                            'temperature': 0.3,
                            'max_output_tokens': 4000,
                        }
                    )
                    result_text = response.text
                    break  # 성공하면 루프 종료
                    
                except Exception as e:
                    error_msg = str(e)
                    
                    # Rate Limit 에러 처리
                    if '429' in error_msg or 'quota' in error_msg.lower():
                        retry_count += 1
                        
                        # retry_delay 추출 시도
                        import re
                        delay_match = re.search(r'retry in (\d+(?:\.\d+)?)s', error_msg)
                        
                        if delay_match:
                            wait_time = float(delay_match.group(1)) + 2  # 2초 여유
                        else:
                            wait_time = 60  # 기본 60초 대기
                        
                        if retry_count < max_retries:
                            print(f"⏳ Rate Limit 대기 중 ({stock_info['name']}): {wait_time:.0f}초 후 재시도 ({retry_count}/{max_retries})")
                            time.sleep(wait_time)
                        else:
                            print(f"⚠️ AI 분석 실패 ({stock_info['name']}): Rate Limit 초과")
                            result_text = "{}"
                            break
                    else:
                        # 다른 에러는 즉시 실패
                        print(f"⚠️ AI 분석 실패 ({stock_info['name']}): {e}")
                        result_text = "{}"
                        break
            
            # 결과 파싱 (간단한 점수와 의견만)
            import json
            import re
            
            json_match = re.search(r'```json\s*(\{.*?\})\s*```', result_text, re.DOTALL)
            if not json_match:
                json_match = re.search(r'(\{.*\})', result_text, re.DOTALL)
            
            if json_match:
                analysis_data = json.loads(json_match.group(1))
            else:
                analysis_data = {}
            
            return {
                'stock_info': stock_info,
                'original_data': stock,
                'analysis': analysis_data,
                'full_analysis_text': result_text
            }
        
        except Exception as e:
            print(f"⚠️ {stock['name']} 분석 실패: {e}")
            return {
                'stock_info': stock_info if 'stock_info' in locals() else {},
                'original_data': stock,
                'analysis': {},
                'error': str(e)
            }
    
    def _build_brief_analysis_prompt(self, stock_info: Dict, price_data: Dict, news_text: str) -> str:
        """
        간략 분석용 프롬프트 생성
        
        Args:
            stock_info: 종목 정보
            price_data: 주가 정보
            news_text: 뉴스 요약
            
        Returns:
            프롬프트 텍스트
        """
        from datetime import datetime
        import pytz
        
        kst = pytz.timezone('Asia/Seoul')
        now_kst = datetime.now(kst)
        current_date = now_kst.strftime('%Y년 %m월 %d일 %H시 %M분')
        
        price_info_text = self.price_fetcher.format_price_info_for_prompt(price_data, stock_info)
        
        prompt = f"""
# 추천 종목 간략 분석 (워렌버핏 관점)

## 분석 시각
{current_date}

## 종목 정보
- 종목명: {stock_info['name']}
- 티커: {stock_info['ticker']}
- 시장: {stock_info['market']}

{price_info_text}

## 최근 뉴스
{news_text}

## 분석 요청

당신은 워렌버핏의 투자철학을 따르는 전문 애널리스트입니다.
위 종목을 **간략하게** 평가하여 다음 형식으로 응답하세요:

```json
{{
  "종목명": "{stock_info['name']}",
  "티커": "{stock_info['ticker']}",
  "종합점수": "70점 만점 (워렌버핏 7원칙 기준)",
  "투자의견": "매수|보유|관망|매도",
  "한줄평가": "3줄 이내로 핵심 평가",
  "강점_Top3": ["강점1", "강점2", "강점3"],
  "약점_Top3": ["약점1", "약점2", "약점3"],
  "추천근거": "왜 이 종목을 추천하는지 2~3줄",
  "주의사항": "투자 시 주의할 점 1~2줄",
  "신뢰도": "0.0 ~ 1.0 (분석의 신뢰도)"
}}
```

**중요:**
- 간결하고 핵심적인 내용만 포함하세요
- 반드시 JSON 형식으로만 응답하세요
- 웹 검색을 활용하여 최신 정보를 반영하세요
"""
        
        return prompt
    
    def _format_news(self, news_data: List[Dict]) -> str:
        """뉴스 데이터 포맷팅"""
        if not news_data:
            return "최근 뉴스 없음"
        
        text = ""
        for i, news in enumerate(news_data, 1):
            text += f"{i}. {news.get('title', 'N/A')}\n"
            text += f"   출처: {news.get('source', 'N/A')} | {news.get('date', 'N/A')}\n"
            
            if 'summary' in news:
                text += f"   요약: {news['summary']}\n"
            
            text += "\n"
        
        return text
    
    def _generate_summary(self, analysis_result: Dict) -> str:
        """
        전체 분석 요약 생성
        
        Args:
            analysis_result: 분석 결과
            
        Returns:
            요약 텍스트
        """
        from datetime import datetime
        
        korean_count = len(analysis_result['korean'])
        overseas_count = len(analysis_result['overseas'])
        
        summary = f"""
{'='*80}
  📊 추천 종목 AI 분석 요약
{'='*80}

⏰ 분석 완료 시각: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
📈 분석 종목 수: 국내 {korean_count}개 | 해외 {overseas_count}개

{'─'*80}

🇰🇷 국내 Top 추천 종목:

"""
        
        # 한국 종목 중 점수 높은 순 정렬
        korean_sorted = sorted(
            analysis_result['korean'],
            key=lambda x: self._extract_score(x.get('analysis', {})),
            reverse=True
        )
        
        for i, item in enumerate(korean_sorted[:3], 1):
            analysis = item.get('analysis', {})
            stock_info = item.get('stock_info', {})
            
            summary += f"[{i}] {stock_info.get('name', 'N/A')} ({stock_info.get('ticker', 'N/A')})\n"
            summary += f"    종합점수: {analysis.get('종합점수', 'N/A')}\n"
            summary += f"    투자의견: {analysis.get('투자의견', 'N/A')}\n"
            summary += f"    평가: {analysis.get('한줄평가', 'N/A')}\n\n"
        
        summary += "\n" + "─" * 80 + "\n\n"
        summary += "🌎 해외 Top 추천 종목:\n\n"
        
        # 해외 종목 중 점수 높은 순 정렬
        overseas_sorted = sorted(
            analysis_result['overseas'],
            key=lambda x: self._extract_score(x.get('analysis', {})),
            reverse=True
        )
        
        for i, item in enumerate(overseas_sorted[:3], 1):
            analysis = item.get('analysis', {})
            stock_info = item.get('stock_info', {})
            
            summary += f"[{i}] {stock_info.get('name', 'N/A')} ({stock_info.get('ticker', 'N/A')})\n"
            summary += f"    종합점수: {analysis.get('종합점수', 'N/A')}\n"
            summary += f"    투자의견: {analysis.get('투자의견', 'N/A')}\n"
            summary += f"    평가: {analysis.get('한줄평가', 'N/A')}\n\n"
        
        summary += "\n" + "=" * 80 + "\n"
        summary += """
💡 투자 전략 제안:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• 위 종목들은 워렌버핏의 7가지 투자원칙에 따라 평가되었습니다
• 개별 종목을 클릭하여 상세 분석을 확인하세요
• 포트폴리오 구성 시 국내/해외를 적절히 분산하세요
• 장기 투자 관점에서 접근하는 것을 권장합니다
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        
        return summary
    
    def _extract_score(self, analysis: Dict) -> float:
        """
        종합점수를 숫자로 추출
        
        Args:
            analysis: 분석 데이터
            
        Returns:
            점수 (float)
        """
        score_text = analysis.get('종합점수', '0')
        
        # "45/70" 또는 "45점" 형식 처리
        if isinstance(score_text, str):
            import re
            match = re.search(r'(\d+)', score_text)
            if match:
                return float(match.group(1))
        
        return 0.0

