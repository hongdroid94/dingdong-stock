"""
워렌버핏 투자원칙 기반 분석 모듈
워렌버핏의 7가지 투자원칙을 종목 분석에 통합합니다.
"""

from typing import Dict
import google.generativeai as genai
from config import Config


class WarrenBuffettAnalyzer:
    """워렌버핏 투자원칙 분석기"""
    
    # 워렌버핏의 7가지 투자원칙
    PRINCIPLES = [
        "가치 투자 (Value Investing)",
        "장기 투자 (Long-Term Investing)",
        "아는 것에 투자 (Circle of Competence)",
        "안전 마진 확보 (Margin of Safety)",
        "사업의 본질 이해 (Understanding Business)",
        "자본 보존 (Preserve Capital)",
        "집중 투자 (Concentrated Investing)"
    ]
    
    def __init__(self, api_key: str = None):
        """
        Args:
            api_key: Gemini API 키
        """
        self.api_key = api_key or Config.GEMINI_API_KEY
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(Config.GEMINI_MODEL)
    
    def load_principles_text(self) -> str:
        """워렌버핏 투자원칙 문서 로드"""
        try:
            with open('워렌버핏_투자원칙.md', 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            return self._get_default_principles()
    
    def _get_default_principles(self) -> str:
        """기본 투자원칙 텍스트"""
        return """
# 워렌 버핏의 투자 원칙

1. 가치 투자: 내재 가치가 시장 가격보다 높을 때 투자
2. 장기 투자: 가장 좋아하는 보유 기간은 영원하다
3. 아는 것에 투자: 자신이 이해하는 사업 모델에만 투자
4. 안전 마진 확보: 시장 가격과 내재 가치 사이 충분한 완충지대
5. 사업의 본질 이해: 제품, 경영진, 경쟁 우위 철저히 이해
6. 자본 보존: 첫 번째는 잃지 않는 것, 두 번째는 첫 번째를 잊지 않는 것
7. 집중 투자: 소수의 우량 기업에 자본 집중
"""
    
    def build_analysis_prompt(self, stock_info: Dict, news_data: str, price_data: Dict = None) -> str:
        """
        워렌버핏 관점 분석 프롬프트 생성
        
        Args:
            stock_info: 종목 정보 (classify 결과)
            news_data: 수집된 뉴스 데이터
            price_data: 주가 정보 (선택, None이면 AI가 웹 검색)
            
        Returns:
            완성된 프롬프트
        """
        from datetime import datetime
        import pytz
        from stock_price_fetcher import StockPriceFetcher
        
        # 현재 날짜/시간 (한국 시간 기준)
        kst = pytz.timezone('Asia/Seoul')
        now_kst = datetime.now(kst)
        current_date = now_kst.strftime('%Y년 %m월 %d일 %H시 %M분')
        current_date_iso = now_kst.strftime('%Y-%m-%d')
        day_of_week = ['월요일', '화요일', '수요일', '목요일', '금요일', '토요일', '일요일'][now_kst.weekday()]
        
        principles_text = self.load_principles_text()
        
        # 주가 정보 텍스트 생성
        fetcher = StockPriceFetcher()
        price_info_text = fetcher.format_price_info_for_prompt(price_data, stock_info)
        
        prompt = f"""
# 워렌버핏 투자원칙 기반 종목 분석

## ⏰ 분석 기준 시점 (매우 중요!)
- **현재 날짜**: {current_date} ({day_of_week}) [한국 시간]
- **분석 기준일**: {current_date_iso}
- **중요**: 이 날짜를 기준으로 "최신" 뉴스와 시장 상황을 판단하세요
- **과거 데이터 처리**: {current_date_iso} 이전의 오래된 정보는 "과거 데이터"로 명시하세요
- **미래 예측**: {current_date_iso} 이후의 전망은 "미래 예측"으로 명확히 표시하세요

## 분석 대상
- 종목명: {stock_info['name']}
- 티커/코드: {stock_info['ticker']}
- 시장: {stock_info['market']}
- 분류: {'국내 종목' if stock_info['type'] == 'korean' else '해외 종목'}

## 워렌버핏의 투자원칙
{principles_text}

{price_info_text}

## 최근 뉴스 및 시장 동향 (날짜 확인 필수!)
{news_data}

## 🌐 웹 검색 필수 지시사항 (매우 중요!)

**당신은 실시간 웹 검색 기능을 가지고 있습니다. 반드시 웹 검색을 실행하세요!**

**🔴 반드시 웹 검색으로 수집할 정보:**
1. **현재 주가**: "{stock_info['name']}" 또는 "{stock_info['ticker']}"의 최신 주가 (현재가, 전일 종가, 시가, 고가, 저가)
2. **최신 뉴스**: {current_date_iso} 기준 최근 1주일 이내의 뉴스 (최소 10개 이상)
3. **실적 정보**: 최근 분기 실적, 예상 실적, 컨센서스
4. **시장 지표**: 시가총액, PER, PBR, ROE, 부채비율 등
5. **애널리스트 의견**: 최근 투자의견, 목표주가
6. **경쟁사 비교**: 동종 업계 주요 기업 현황
7. **예정 이벤트**: 실적발표일, 배당락일, 주주총회 등

**검색 쿼리 예시:**
- "{stock_info['name']} 주가" 또는 "{stock_info['ticker']} stock price"
- "{stock_info['name']} 최신 뉴스 {current_date_iso}"
- "{stock_info['name']} 실적" 또는 "{stock_info['ticker']} earnings"
- "{stock_info['name']} 목표주가" 또는 "{stock_info['ticker']} target price"
- "{stock_info['name']} 재무제표" 또는 "{stock_info['ticker']} financial"

**⚠️ 중요: 웹 검색 없이 추정하거나 "정보 없음"으로 답변하지 마세요!**
반드시 실시간 웹 검색으로 정확한 정보를 수집한 후 분석하세요.

## 분석 지시사항

당신은 워렌버핏의 투자철학을 깊이 이해하고 있는 가치투자 전문가이며,
**실시간 웹 검색 기능**을 활용하여 최신 정보를 기반으로 분석합니다.

**🔴 날짜 기준 분석 원칙 (절대 준수):**
1. 제공된 뉴스의 날짜를 반드시 확인하세요
2. {current_date_iso} 기준으로 "최근", "과거", "미래"를 구분하세요
3. 1주일 이상 오래된 뉴스는 "과거 데이터"로 명시하세요
4. 현재 날짜({current_date_iso})에 가장 가까운 뉴스에 더 높은 가중치를 두세요
5. 향후 예상 이벤트는 구체적인 날짜와 함께 "미래 전망"으로 표시하세요
6. 시장 상황 분석 시 "{current_date} 현재"라는 표현을 사용하세요

위의 종목을 워렌버핏의 7가지 투자원칙에 따라 철저히 분석하세요.

**응답 형식 (반드시 JSON 형식으로 응답):**

```json
{{
  "분석기준정보": {{
    "분석일시": "{current_date}",
    "분석기준일": "{current_date_iso}",
    "요일": "{day_of_week}"
  }},
  "종목정보": {{
    "종목명": "{stock_info['name']}",
    "티커코드": "{stock_info['ticker']}",
    "시장": "{stock_info['market']}",
    "분류": "{'한국' if stock_info['type'] == 'korean' else '해외'}"
  }},
  "시장개요": "{current_date} 현재 시장 상황과 종목 포지션을 3~5줄로 요약. 반드시 날짜를 명시하세요.",
  "워렌버핏_7원칙_평가": {{
    "가치투자": {{
      "점수": "1~10점",
      "평가": "내재가치 vs 시장가격 분석",
      "근거링크": ["링크1", "링크2"]
    }},
    "장기투자": {{
      "점수": "1~10점",
      "평가": "장기 성장성 및 지속가능성",
      "근거링크": ["링크1", "링크2"]
    }},
    "Circle_of_Competence": {{
      "점수": "1~10점",
      "평가": "사업 모델의 이해 용이성",
      "근거링크": ["링크1"]
    }},
    "안전마진": {{
      "점수": "1~10점",
      "평가": "현재 가격의 안전마진 수준",
      "근거링크": ["링크1"]
    }},
    "사업본질이해": {{
      "점수": "1~10점",
      "평가": "경쟁우위, 브랜드, 경영진 평가",
      "근거링크": ["링크1", "링크2"]
    }},
    "자본보존": {{
      "점수": "1~10점",
      "평가": "리스크 수준 및 자본 손실 가능성",
      "근거링크": ["링크1"]
    }},
    "집중투자가치": {{
      "점수": "1~10점",
      "평가": "포트폴리오 핵심 종목으로서의 가치",
      "근거링크": ["링크1"]
    }}
  }},
  "종합점수": "70점 만점 (7개 원칙 합산)",
  "투자의견": "매수 | 보유 | 관망 | 매도",
  "투자의견_상세": "2~3줄 요약",
  "핵심이슈_Top5": [
    {{
      "이슈": "이슈 제목",
      "발생일자": "YYYY-MM-DD 형식 (뉴스 날짜 기준)",
      "시간경과": "X일 전 또는 최근",
      "영향도": "-5 ~ +5",
      "확신도": "0.0 ~ 1.0",
      "요약": "2줄 요약 (날짜 정보 포함)",
      "근거링크": ["링크1", "링크2"]
    }}
  ],
  "현재가격정보": {{
    "현재가": "웹 검색으로 확인한 최신 주가 (숫자)",
    "전일종가": "전일 종가 (숫자)",
    "등락률": "전일 대비 등락률 (%)",
    "거래량": "거래량",
    "시가총액": "시가총액",
    "52주최고가": "52주 최고가",
    "52주최저가": "52주 최저가",
    "정보출처": "주가 정보 출처 링크",
    "확인시각": "{current_date_iso} XX:XX"
  }},
  "목표가_분석": {{
    "현재가": "위에서 웹 검색으로 확인한 현재가",
    "목표가": "워렌버핏 관점 적정가 (구체적 숫자)",
    "상승여력": "퍼센트 (숫자로 계산)",
    "근거": "목표가 산정 근거 2~3줄",
    "애널리스트평균목표가": "웹 검색으로 확인한 컨센서스 목표가"
  }},
  "리스크_요인": [
    "리스크1 설명",
    "리스크2 설명",
    "리스크3 설명"
  ],
  "촉매_이벤트": [
    {{
      "날짜": "YYYY-MM-DD (구체적인 날짜 또는 2025-11 같은 예상시기)",
      "D-Day": "{current_date_iso} 기준으로 며칠 남았는지 계산",
      "이벤트": "실적발표/신제품/정책 등",
      "예상영향": "긍정/부정/중립",
      "중요도": "1~5점"
    }}
  ],
  "출처목록": [
    {{
      "제목": "기사 제목",
      "매체": "매체명",
      "게시일": "YYYY-MM-DD 형식",
      "시간차": "{current_date_iso}로부터 며칠 전인지 계산",
      "링크": "URL"
    }}
  ]
}}
```

**🔴 중요 체크리스트 (반드시 확인):**
1. **웹 검색 필수**: 주가, 뉴스, 실적을 반드시 웹 검색으로 확인하세요
2. **현재가 필수**: "추정불가"가 아닌 웹 검색으로 확인한 실제 주가를 기재하세요
3. 반드시 JSON 형식으로만 응답하세요
4. 모든 날짜는 YYYY-MM-DD 형식으로 표기하세요
5. "{current_date} 현재"라는 시간 표현을 반드시 사용하세요
6. 뉴스의 날짜를 확인하고 {current_date_iso}로부터 며칠 전인지 명시하세요
7. 미래 이벤트는 {current_date_iso}로부터 D-Day를 계산하세요
8. 1주일 이상 오래된 정보는 "과거 데이터" 또는 "X일 전 정보"라고 명시하세요
9. 최신 뉴스에 더 높은 가중치를 두고 분석하세요
10. 워렌버핏의 보수적이고 신중한 관점을 유지하세요
11. 불확실한 부분은 솔직하게 언급하되, 웹 검색으로 확인 가능한 정보는 반드시 검색하세요
12. 모든 주장에는 근거 링크와 날짜를 포함하세요

**❌ 절대 금지:**
- "추정불가", "정보 없음", "확인 불가" 같은 답변 금지
- 웹 검색 없이 추정하거나 상상으로 답변 금지
- 주가 정보를 "N/A"로 표시 금지
- 반드시 실시간 웹 검색을 실행하여 정확한 정보를 수집하세요!
"""
        
        return prompt
    
    def analyze(self, stock_info: Dict, news_data: str, price_data: Dict = None) -> str:
        """
        워렌버핏 관점 분석 실행 (웹 검색 기반)
        
        Args:
            stock_info: 종목 정보
            news_data: 뉴스 데이터
            price_data: 주가 정보 (선택)
            
        Returns:
            JSON 형식의 분석 결과
        """
        prompt = self.build_analysis_prompt(stock_info, news_data, price_data)
        
        try:
            # Google Search Grounding 활성화
            from google.generativeai.types import content_types
            
            # 웹 검색 도구 설정
            tools = [
                content_types.Tool(
                    google_search_retrieval=content_types.GoogleSearchRetrievalConfig()
                )
            ]
            
            response = self.model.generate_content(
                prompt,
                generation_config={
                    'temperature': 0.3,  # 사실 기반 분석
                    'max_output_tokens': 8000,
                },
                tools=tools  # 웹 검색 활성화
            )
            return response.text
        except Exception as e:
            # 웹 검색 실패 시 일반 모드로 재시도
            print(f"웹 검색 모드 실패, 일반 모드로 재시도: {e}")
            try:
                response = self.model.generate_content(
                    prompt,
                    generation_config={
                        'temperature': 0.3,
                        'max_output_tokens': 8000,
                    }
                )
                return response.text
            except Exception as e2:
                raise Exception(f"분석 중 오류 발생: {e2}")

