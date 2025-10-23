"""
딩동스톡 macOS 앱 빌드 설정
"""

from setuptools import setup

APP = ['run_gui.py']
DATA_FILES = [
    ('', ['워렌버핏_투자원칙.md', '뉴스_리서치_프롬프트_템플릿_A.txt']),
    ('', ['.env.example'])
]

OPTIONS = {
    'argv_emulation': True,
    'packages': [
        'tkinter',
        'google',
        'requests',
        'bs4',
        'feedparser',
        'pandas',
        'numpy',
        'pytz',
        'dateutil',
        'colorama',
        'tqdm',
        'python_dotenv',
    ],
    'includes': [
        'stock_classifier',
        'news_collector',
        'warren_buffett_analyzer',
        'stock_price_fetcher',
        'stock_recommender',
        'recommendation_analyzer',
        'config',
        'stock_analyzer_gui',
    ],
    'excludes': [
        'test_integration',
        'matplotlib',
        'scipy',
        'IPython',
        'jupyter',
    ],
    'iconfile': None,  # 아이콘 파일이 있다면 경로 지정
    'plist': {
        'CFBundleName': '딩동스톡',
        'CFBundleDisplayName': '딩동스톡 - AI 종목 분석',
        'CFBundleIdentifier': 'com.vibecoding.dingdongstock',
        'CFBundleVersion': '1.0.0',
        'CFBundleShortVersionString': '1.0.0',
        'NSHighResolutionCapable': True,
        'LSMinimumSystemVersion': '10.13',
        'CFBundleDocumentTypes': [],
    },
    'optimize': 2,
}

setup(
    name='딩동스톡',
    version='1.0.0',
    description='워렌버핏 투자원칙 기반 AI 종목 분석 시스템',
    author='VibeCoding',
    app=APP,
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)

