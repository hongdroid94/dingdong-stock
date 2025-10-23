#!/usr/bin/env python3
"""
딩동스톡 GUI 실행 파일
종목 AI 분석 GUI를 실행합니다.
"""

import tkinter as tk
from stock_analyzer_gui import StockAnalyzerGUI


def main():
    """GUI 실행"""
    print("=" * 60)
    print("  딩동스톡 - 종목 AI 분석 GUI 시작")
    print("=" * 60)
    print()
    
    root = tk.Tk()
    app = StockAnalyzerGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()

