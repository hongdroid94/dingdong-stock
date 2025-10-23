"""
종목 분석 GUI - Tkinter 기반
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import json
import re
from datetime import datetime
from threading import Thread

from stock_classifier import StockClassifier
from news_collector import NewsCollector
from warren_buffett_analyzer import WarrenBuffettAnalyzer
from stock_price_fetcher import StockPriceFetcher
from stock_recommender import StockRecommender
from recommendation_analyzer import RecommendationAnalyzer
from config import Config


class StockAnalyzerGUI:
    """종목 분석 GUI 메인 클래스"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("딩동스톡 - 종목 AI 분석 (워렌버핏 관점)")
        self.root.geometry("1200x800")
        self.root.resizable(True, True)
        
        # 분석 중 플래그
        self.is_analyzing = False
        
        # GUI 구성
        self._setup_ui()
        
        # 분석기 초기화
        try:
            Config.validate()
            self.analyzer = WarrenBuffettAnalyzer()
        except ValueError as e:
            messagebox.showerror("설정 오류", str(e))
            self.root.destroy()
    
    def _setup_ui(self):
        """UI 구성"""
        # 스타일 설정
        style = ttk.Style()
        style.theme_use('clam')
        
        # 메인 프레임
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 그리드 가중치 설정
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # 1. 헤더 영역
        self._create_header(main_frame)
        
        # 2. 입력 영역
        self._create_input_area(main_frame)
        
        # 3. 결과 영역
        self._create_result_area(main_frame)
        
        # 4. 상태바
        self._create_statusbar(main_frame)
    
    def _create_header(self, parent):
        """헤더 영역"""
        header_frame = ttk.Frame(parent)
        header_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        title_label = ttk.Label(
            header_frame,
            text="📈 딩동스톡 - 종목 AI 분석",
            font=("Arial", 20, "bold")
        )
        title_label.pack(side=tk.TOP, pady=5)
        
        subtitle_label = ttk.Label(
            header_frame,
            text="워렌버핏의 투자원칙 기반 AI 분석 시스템",
            font=("Arial", 11)
        )
        subtitle_label.pack(side=tk.TOP)
    
    def _create_input_area(self, parent):
        """입력 영역"""
        input_frame = ttk.LabelFrame(parent, text="종목 분석 & 자동 추천", padding="10")
        input_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 종목명 입력
        input_container = ttk.Frame(input_frame)
        input_container.pack(fill=tk.X, pady=5)
        
        ttk.Label(input_container, text="종목명/티커:", font=("Arial", 10)).pack(side=tk.LEFT, padx=(0, 10))
        
        self.stock_entry = ttk.Entry(input_container, font=("Arial", 12), width=30)
        self.stock_entry.pack(side=tk.LEFT, padx=(0, 10))
        self.stock_entry.bind('<Return>', lambda e: self.start_analysis())
        
        # 분석 버튼
        self.analyze_button = ttk.Button(
            input_container,
            text="🔍 분석 시작",
            command=self.start_analysis,
            style="Accent.TButton"
        )
        self.analyze_button.pack(side=tk.LEFT, padx=5)
        
        # 자동 추천 버튼 (새로 추가)
        self.recommend_button = ttk.Button(
            input_container,
            text="✨ 자동 추천 Top 5",
            command=self.start_auto_recommendation,
            style="Accent.TButton"
        )
        self.recommend_button.pack(side=tk.LEFT, padx=5)
        
        # 예시 텍스트
        example_label = ttk.Label(
            input_frame,
            text="예시: 삼성전자, SK하이닉스, 005930, NVDA, AAPL, TSLA | 또는 '자동 추천' 클릭",
            font=("Arial", 9),
            foreground="gray"
        )
        example_label.pack(anchor=tk.W, pady=(5, 0))
    
    def _create_result_area(self, parent):
        """결과 영역"""
        result_frame = ttk.LabelFrame(parent, text="분석 결과", padding="10")
        result_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(0, weight=1)
        
        # 탭 생성
        self.notebook = ttk.Notebook(result_frame)
        self.notebook.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 탭 1: 종합 분석
        self.summary_text = scrolledtext.ScrolledText(
            self.notebook,
            wrap=tk.WORD,
            font=("Consolas", 10),
            bg="#ffffff",
            fg="#000000",
            insertbackground="#000000"
        )
        self.notebook.add(self.summary_text, text="📊 종합 분석")
        
        # 탭 2: 워렌버핏 7원칙
        self.principles_text = scrolledtext.ScrolledText(
            self.notebook,
            wrap=tk.WORD,
            font=("Consolas", 10),
            bg="#ffffff",
            fg="#000000",
            insertbackground="#000000"
        )
        self.notebook.add(self.principles_text, text="💎 워렌버핏 7원칙")
        
        # 탭 3: 뉴스 & 이슈
        self.news_text = scrolledtext.ScrolledText(
            self.notebook,
            wrap=tk.WORD,
            font=("Consolas", 10),
            bg="#ffffff",
            fg="#000000",
            insertbackground="#000000"
        )
        self.notebook.add(self.news_text, text="📰 뉴스 & 이슈")
        
        # 탭 4: 자동 추천 (새로 추가)
        self.recommendation_text = scrolledtext.ScrolledText(
            self.notebook,
            wrap=tk.WORD,
            font=("Consolas", 10),
            bg="#ffffff",
            fg="#000000",
            insertbackground="#000000"
        )
        self.notebook.add(self.recommendation_text, text="✨ 자동 추천")
        
        # 탭 5: 원본 JSON
        self.json_text = scrolledtext.ScrolledText(
            self.notebook,
            wrap=tk.WORD,
            font=("Consolas", 9),
            bg="#1e1e1e",
            fg="#d4d4d4",
            insertbackground="#d4d4d4"
        )
        self.notebook.add(self.json_text, text="📄 원본 데이터")
    
    def _create_statusbar(self, parent):
        """상태바"""
        statusbar_frame = ttk.Frame(parent)
        statusbar_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.status_label = ttk.Label(
            statusbar_frame,
            text="대기 중...",
            font=("Arial", 9),
            foreground="gray"
        )
        self.status_label.pack(side=tk.LEFT)
        
        self.progress = ttk.Progressbar(
            statusbar_frame,
            mode='indeterminate',
            length=200
        )
        self.progress.pack(side=tk.RIGHT, padx=(10, 0))
    
    def start_analysis(self):
        """분석 시작"""
        if self.is_analyzing:
            messagebox.showwarning("알림", "이미 분석이 진행 중입니다.")
            return
        
        stock_input = self.stock_entry.get().strip()
        if not stock_input:
            messagebox.showwarning("입력 오류", "종목명 또는 티커를 입력하세요.")
            return
        
        # 비동기로 분석 실행
        self.is_analyzing = True
        self.analyze_button.config(state='disabled')
        self.recommend_button.config(state='disabled')
        self.progress.start()
        
        # 결과 영역 초기화
        self._clear_results()
        
        # 별도 스레드에서 분석 실행
        thread = Thread(target=self._run_analysis, args=(stock_input,), daemon=True)
        thread.start()
    
    def start_auto_recommendation(self):
        """자동 추천 시작"""
        if self.is_analyzing:
            messagebox.showwarning("알림", "이미 분석이 진행 중입니다.")
            return
        
        # 확인 메시지
        response = messagebox.askyesno(
            "자동 추천 종목 분석",
            "실시간 시장 데이터를 기반으로 투자 유망 종목 Top 5를 추천합니다.\n\n"
            "• 국내 시장: 5개 종목\n"
            "• 해외 시장: 5개 종목\n"
            "• 분석 시간: 약 3~5분 소요\n\n"
            "시작하시겠습니까?"
        )
        
        if not response:
            return
        
        # 비동기로 추천 실행
        self.is_analyzing = True
        self.analyze_button.config(state='disabled')
        self.recommend_button.config(state='disabled')
        self.progress.start()
        
        # 결과 영역 초기화
        self._clear_results()
        
        # 자동 추천 탭으로 전환
        self.notebook.select(3)  # 4번째 탭 (자동 추천)
        
        # 별도 스레드에서 추천 실행
        thread = Thread(target=self._run_auto_recommendation, daemon=True)
        thread.start()
    
    def _run_analysis(self, stock_input: str):
        """실제 분석 실행 (백그라운드)"""
        try:
            # 1. 종목 분류
            self._update_status("종목 분류 중...")
            stock_info = StockClassifier.classify(stock_input)
            
            # 2. 주가 정보 수집 (무료 API 우선)
            self._update_status(f"'{stock_info['name']}' 주가 정보 수집 중...")
            price_fetcher = StockPriceFetcher()
            price_data = price_fetcher.fetch_price(stock_info)
            
            if price_data:
                self._update_status(f"✓ 주가 확인: {price_data['현재가']}")
            else:
                self._update_status("⚠️ API 실패 - AI 웹 검색으로 주가 확인 예정")
            
            # 3. 뉴스 수집
            self._update_status(f"'{stock_info['name']}' 뉴스 수집 중...")
            collector = NewsCollector(date_range_hours=72)
            news_data = collector.collect_all_news(
                tickers=[stock_info['name'], stock_info['ticker']]
            )
            
            # 뉴스 포맷팅
            news_text = self._format_news_for_analysis(news_data)
            
            # 4. AI 분석 (주가 정보 포함)
            self._update_status("워렌버핏 관점 AI 분석 중... (1~3분 소요)")
            result_text = self.analyzer.analyze(stock_info, news_text, price_data)
            
            # 5. 결과 파싱 및 표시
            self._update_status("결과 정리 중...")
            self._display_results(result_text, stock_info, price_data)
            
            self._update_status(f"✅ 분석 완료: {stock_info['name']} ({datetime.now().strftime('%H:%M:%S')})")
            
        except Exception as e:
            self._update_status(f"❌ 오류 발생: {str(e)}")
            messagebox.showerror("분석 오류", f"분석 중 오류가 발생했습니다:\n\n{str(e)}")
        
        finally:
            self.is_analyzing = False
            self.root.after(0, lambda: self.analyze_button.config(state='normal'))
            self.root.after(0, lambda: self.recommend_button.config(state='normal'))
            self.root.after(0, self.progress.stop)
    
    def _run_auto_recommendation(self):
        """자동 추천 실행 (백그라운드)"""
        try:
            # 1. 추천 종목 수집
            self._update_status("📊 실시간 시장 데이터 수집 중...")
            recommender = StockRecommender()
            recommendations = recommender.get_recommended_stocks()
            
            # 2. 추천 종목 표시 (간략)
            self._update_status("추천 종목 목록 생성 중...")
            display_text = recommender.format_recommendations_for_display(recommendations)
            
            self.root.after(0, lambda: self.recommendation_text.delete(1.0, tk.END))
            self.root.after(0, lambda: self.recommendation_text.insert(1.0, display_text))
            
            # 3. AI 상세 분석 (선택적)
            response = messagebox.askyesno(
                "AI 상세 분석",
                f"총 {len(recommendations['korean']) + len(recommendations['overseas'])}개 종목 수집 완료!\n\n"
                "워렌버핏 투자원칙 기반으로 각 종목을 AI 분석하시겠습니까?\n"
                "(약 3~5분 소요)"
            )
            
            if response:
                self._update_status("AI 상세 분석 시작...")
                
                api_key = Config.GEMINI_API_KEY
                analyzer = RecommendationAnalyzer(api_key)
                
                def status_callback(msg):
                    self._update_status(msg)
                
                analysis_result = analyzer.analyze_recommendations(recommendations, status_callback)
                
                # 분석 결과 표시
                self._display_recommendation_analysis(analysis_result)
                
                self._update_status(f"✅ AI 분석 완료: {datetime.now().strftime('%H:%M:%S')}")
            else:
                self._update_status(f"✅ 추천 종목 수집 완료: {datetime.now().strftime('%H:%M:%S')}")
        
        except Exception as e:
            self._update_status(f"❌ 오류 발생: {str(e)}")
            messagebox.showerror("추천 오류", f"추천 중 오류가 발생했습니다:\n\n{str(e)}")
        
        finally:
            self.is_analyzing = False
            self.root.after(0, lambda: self.analyze_button.config(state='normal'))
            self.root.after(0, lambda: self.recommend_button.config(state='normal'))
            self.root.after(0, self.progress.stop)
    
    def _format_news_for_analysis(self, news_data: dict) -> str:
        """뉴스 데이터 포맷팅"""
        text = "# 최근 뉴스 데이터\n\n"
        
        text += f"## 한국 뉴스 ({len(news_data['korean_news'])}개)\n\n"
        for i, news in enumerate(news_data['korean_news'][:15], 1):
            text += f"{i}. {news['title']}\n"
            text += f"   링크: {news['link']}\n\n"
        
        text += f"\n## 해외 뉴스 ({len(news_data['global_news'])}개)\n\n"
        for i, news in enumerate(news_data['global_news'][:15], 1):
            text += f"{i}. {news['title']}\n"
            text += f"   Link: {news['link']}\n\n"
        
        return text
    
    def _display_results(self, result_text: str, stock_info: dict, price_data: dict = None):
        """결과 표시"""
        try:
            # JSON 추출 (```json ... ``` 또는 { ... } 형식)
            json_match = re.search(r'```json\s*(\{.*?\})\s*```', result_text, re.DOTALL)
            if not json_match:
                json_match = re.search(r'(\{.*\})', result_text, re.DOTALL)
            
            if json_match:
                json_str = json_match.group(1)
                data = json.loads(json_str)
                
                # 각 탭에 데이터 표시
                self.root.after(0, lambda: self._fill_summary_tab(data))
                self.root.after(0, lambda: self._fill_principles_tab(data))
                self.root.after(0, lambda: self._fill_news_tab(data))
                self.root.after(0, lambda: self._fill_json_tab(json_str))
            else:
                # JSON 파싱 실패 시 원본 텍스트 표시
                self.root.after(0, lambda: self._show_raw_text(result_text))
                
        except json.JSONDecodeError as e:
            self.root.after(0, lambda: self._show_raw_text(result_text))
            messagebox.showwarning("파싱 경고", f"JSON 파싱 실패. 원본 텍스트를 표시합니다.\n\n{str(e)}")
    
    def _fill_summary_tab(self, data: dict):
        """종합 분석 탭 채우기"""
        self.summary_text.delete(1.0, tk.END)
        
        info = data.get('종목정보', {})
        analysis_info = data.get('분석기준정보', {})
        
        text = f"""
{'='*80}
  종목 종합 분석 리포트
{'='*80}

⏰ 분석 기준 정보
  • 분석 일시: {analysis_info.get('분석일시', 'N/A')}
  • 분석 기준일: {analysis_info.get('분석기준일', 'N/A')}
  • 요일: {analysis_info.get('요일', 'N/A')}

{'─'*80}

📌 종목 정보
  • 종목명: {info.get('종목명', 'N/A')}
  • 티커/코드: {info.get('티커코드', 'N/A')}
  • 시장: {info.get('시장', 'N/A')}
  • 분류: {info.get('분류', 'N/A')}

{'─'*80}

📊 시장 개요
{data.get('시장개요', 'N/A')}

{'─'*80}

💰 현재 가격 정보
"""
        price_info = data.get('현재가격정보', {})
        if price_info:
            text += f"""
  • 현재가: {price_info.get('현재가', 'N/A')}
  • 전일종가: {price_info.get('전일종가', 'N/A')}
  • 등락률: {price_info.get('등락률', 'N/A')}
  • 거래량: {price_info.get('거래량', 'N/A')}
  • 시가총액: {price_info.get('시가총액', 'N/A')}
  • 52주 최고가: {price_info.get('52주최고가', 'N/A')} / 최저가: {price_info.get('52주최저가', 'N/A')}
  • 확인시각: {price_info.get('확인시각', 'N/A')}
  • 출처: {price_info.get('정보출처', 'N/A')}
"""
        
        text += f"""
{'─'*80}

💯 워렌버핏 7원칙 종합 점수
  ⭐ {data.get('종합점수', 'N/A')} / 70점

{'─'*80}

💡 투자 의견
  의견: {data.get('투자의견', 'N/A')}
  
  상세:
  {data.get('투자의견_상세', 'N/A')}

{'─'*80}

🎯 목표가 분석
"""
        target = data.get('목표가_분석', {})
        text += f"""
  • 현재가: {target.get('현재가', 'N/A')}
  • 워렌버핏 관점 목표가: {target.get('목표가', 'N/A')}
  • 애널리스트 평균 목표가: {target.get('애널리스트평균목표가', 'N/A')}
  • 상승여력: {target.get('상승여력', 'N/A')}
  • 근거: {target.get('근거', 'N/A')}

{'─'*80}

⚠️  주요 리스크 요인
"""
        for i, risk in enumerate(data.get('리스크_요인', []), 1):
            text += f"  {i}. {risk}\n"
        
        text += f"\n{'─'*80}\n\n"
        text += f"생성 시각: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        
        self.summary_text.insert(1.0, text)
    
    def _fill_principles_tab(self, data: dict):
        """워렌버핏 7원칙 탭 채우기"""
        self.principles_text.delete(1.0, tk.END)
        
        text = f"""
{'='*80}
  워렌버핏의 7가지 투자원칙 평가
{'='*80}

"""
        principles = data.get('워렌버핏_7원칙_평가', {})
        
        principle_names = {
            '가치투자': '💎 가치 투자 (Value Investing)',
            '장기투자': '⏰ 장기 투자 (Long-Term Investing)',
            'Circle_of_Competence': '🎯 아는 것에 투자 (Circle of Competence)',
            '안전마진': '🛡️  안전 마진 확보 (Margin of Safety)',
            '사업본질이해': '🏢 사업의 본질 이해 (Understanding Business)',
            '자본보존': '💰 자본 보존 (Preserve Capital)',
            '집중투자가치': '🎲 집중 투자 가치 (Concentrated Investing)'
        }
        
        for key, name in principle_names.items():
            principle = principles.get(key, {})
            text += f"\n{name}\n"
            text += f"{'─'*80}\n"
            text += f"점수: {principle.get('점수', 'N/A')} / 10점\n\n"
            text += f"평가:\n{principle.get('평가', 'N/A')}\n\n"
            
            links = principle.get('근거링크', [])
            if links:
                text += "근거 링크:\n"
                for link in links:
                    text += f"  • {link}\n"
            text += "\n"
        
        text += f"\n{'='*80}\n"
        text += f"💯 종합 점수: {data.get('종합점수', 'N/A')} / 70점\n"
        text += f"💡 투자 의견: {data.get('투자의견', 'N/A')}\n"
        
        self.principles_text.insert(1.0, text)
    
    def _fill_news_tab(self, data: dict):
        """뉴스 & 이슈 탭 채우기"""
        self.news_text.delete(1.0, tk.END)
        
        text = f"""
{'='*80}
  핵심 이슈 및 뉴스 분석
{'='*80}

"""
        issues = data.get('핵심이슈_Top5', [])
        for i, issue in enumerate(issues, 1):
            text += f"\n[이슈 #{i}] {issue.get('이슈', 'N/A')}\n"
            text += f"{'─'*80}\n"
            발생일자 = issue.get('발생일자', 'N/A')
            시간경과 = issue.get('시간경과', '')
            text += f"발생일자: {발생일자} ({시간경과})\n"
            text += f"영향도: {issue.get('영향도', 'N/A')} / 확신도: {issue.get('확신도', 'N/A')}\n\n"
            text += f"{issue.get('요약', 'N/A')}\n\n"
            
            links = issue.get('근거링크', [])
            if links:
                text += "근거:\n"
                for link in links:
                    text += f"  • {link}\n"
            text += "\n"
        
        text += f"\n{'='*80}\n"
        text += "📅 예정된 촉매 이벤트\n"
        text += f"{'='*80}\n\n"
        
        events = data.get('촉매_이벤트', [])
        for event in events:
            날짜 = event.get('날짜', 'N/A')
            d_day = event.get('D-Day', '')
            중요도 = event.get('중요도', '')
            text += f"• {날짜}"
            if d_day:
                text += f" ({d_day})"
            if 중요도:
                text += f" [중요도: {중요도}]"
            text += f": {event.get('이벤트', 'N/A')}\n"
            text += f"  예상영향: {event.get('예상영향', 'N/A')}\n\n"
        
        text += f"\n{'='*80}\n"
        text += "📚 출처 목록\n"
        text += f"{'='*80}\n\n"
        
        sources = data.get('출처목록', [])
        for i, source in enumerate(sources, 1):
            게시일 = source.get('게시일', source.get('날짜', 'N/A'))
            시간차 = source.get('시간차', '')
            text += f"{i}. {source.get('제목', 'N/A')}\n"
            text += f"   {source.get('매체', 'N/A')} | {게시일}"
            if 시간차:
                text += f" ({시간차})"
            text += "\n"
            text += f"   {source.get('링크', 'N/A')}\n\n"
        
        self.news_text.insert(1.0, text)
    
    def _fill_json_tab(self, json_str: str):
        """원본 JSON 탭 채우기"""
        self.json_text.delete(1.0, tk.END)
        
        try:
            # JSON 예쁘게 포맷팅
            data = json.loads(json_str)
            formatted = json.dumps(data, ensure_ascii=False, indent=2)
            self.json_text.insert(1.0, formatted)
        except:
            self.json_text.insert(1.0, json_str)
    
    def _display_recommendation_analysis(self, analysis_result: dict):
        """추천 종목 AI 분석 결과 표시"""
        text = analysis_result.get('summary', '')
        
        # 상세 분석 추가
        text += "\n\n" + "=" * 80 + "\n"
        text += "  📋 전체 종목 상세 분석\n"
        text += "=" * 80 + "\n\n"
        
        # 한국 종목
        text += "🇰🇷 국내 종목 상세 분석\n"
        text += "─" * 80 + "\n\n"
        
        for i, item in enumerate(analysis_result.get('korean', []), 1):
            stock_info = item.get('stock_info', {})
            analysis = item.get('analysis', {})
            
            text += f"[{i}] {stock_info.get('name', 'N/A')} ({stock_info.get('ticker', 'N/A')})\n"
            text += f"{'─'*80}\n"
            text += f"종합점수: {analysis.get('종합점수', 'N/A')}\n"
            text += f"투자의견: {analysis.get('투자의견', 'N/A')}\n"
            text += f"신뢰도: {analysis.get('신뢰도', 'N/A')}\n\n"
            
            text += f"평가:\n{analysis.get('한줄평가', 'N/A')}\n\n"
            
            strengths = analysis.get('강점_Top3', [])
            if strengths:
                text += "✅ 강점:\n"
                for j, s in enumerate(strengths, 1):
                    text += f"  {j}. {s}\n"
                text += "\n"
            
            weaknesses = analysis.get('약점_Top3', [])
            if weaknesses:
                text += "⚠️ 약점:\n"
                for j, w in enumerate(weaknesses, 1):
                    text += f"  {j}. {w}\n"
                text += "\n"
            
            text += f"추천근거:\n{analysis.get('추천근거', 'N/A')}\n\n"
            text += f"주의사항:\n{analysis.get('주의사항', 'N/A')}\n\n"
            text += "\n"
        
        # 해외 종목
        text += "\n" + "=" * 80 + "\n\n"
        text += "🌎 해외 종목 상세 분석\n"
        text += "─" * 80 + "\n\n"
        
        for i, item in enumerate(analysis_result.get('overseas', []), 1):
            stock_info = item.get('stock_info', {})
            analysis = item.get('analysis', {})
            
            text += f"[{i}] {stock_info.get('name', 'N/A')} ({stock_info.get('ticker', 'N/A')})\n"
            text += f"{'─'*80}\n"
            text += f"종합점수: {analysis.get('종합점수', 'N/A')}\n"
            text += f"투자의견: {analysis.get('투자의견', 'N/A')}\n"
            text += f"신뢰도: {analysis.get('신뢰도', 'N/A')}\n\n"
            
            text += f"평가:\n{analysis.get('한줄평가', 'N/A')}\n\n"
            
            strengths = analysis.get('강점_Top3', [])
            if strengths:
                text += "✅ 강점:\n"
                for j, s in enumerate(strengths, 1):
                    text += f"  {j}. {s}\n"
                text += "\n"
            
            weaknesses = analysis.get('약점_Top3', [])
            if weaknesses:
                text += "⚠️ 약점:\n"
                for j, w in enumerate(weaknesses, 1):
                    text += f"  {j}. {w}\n"
                text += "\n"
            
            text += f"추천근거:\n{analysis.get('추천근거', 'N/A')}\n\n"
            text += f"주의사항:\n{analysis.get('주의사항', 'N/A')}\n\n"
            text += "\n"
        
        self.recommendation_text.delete(1.0, tk.END)
        self.recommendation_text.insert(1.0, text)
    
    def _show_raw_text(self, text: str):
        """원본 텍스트 표시 (파싱 실패 시)"""
        self.summary_text.delete(1.0, tk.END)
        self.summary_text.insert(1.0, text)
    
    def _clear_results(self):
        """결과 영역 초기화"""
        self.summary_text.delete(1.0, tk.END)
        self.principles_text.delete(1.0, tk.END)
        self.news_text.delete(1.0, tk.END)
        self.json_text.delete(1.0, tk.END)
    
    def _update_status(self, message: str):
        """상태바 업데이트"""
        self.root.after(0, lambda: self.status_label.config(text=message))


def main():
    """메인 실행 함수"""
    root = tk.Tk()
    app = StockAnalyzerGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()

