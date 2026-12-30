# -*- coding: utf-8 -*-
"""아티켓 파이프라인 설정 — 지역/장르/출력 경로"""

# ── 지역 코드 (KOPIS 공통코드 PDF 기준: signgucode = 행정표준코드 앞 2자리) ──
# https://kopis.or.kr/por/cs/openapi/openApiList.do
REGIONS = {
    "서울":  {"signgucode": "11"},
    "부산":  {"signgucode": "26"},
    "대구":  {"signgucode": "27"},
    "인천":  {"signgucode": "28"},
    "광주":  {"signgucode": "29"},
    "대전":  {"signgucode": "30"},
    "울산":  {"signgucode": "31"},
    "세종":  {"signgucode": "29010"},   # 세종특별자치시 (KOPIS 실측 검증 완료)
    "경기":  {"signgucode": "41"},
    "강원":  {"signgucode": "42"},
    "충북":  {"signgucode": "43"},
    "충남":  {"signgucode": "44"},
    "전북":  {"signgucode": "45"},
    "전남":  {"signgucode": "46"},
    "경북":  {"signgucode": "47"},
    "경남":  {"signgucode": "48"},      # 창원·김해·양산 등 경남 전체 포함
    "제주":  {"signgucode": "49"},
}

# ── 장르 코드 (KOPIS 공통코드) ──
GENRES = {
    "GGGA": "뮤지컬",
    "AAAA": "연극",
    "CCCA": "클래식",
    "CCCC": "국악",
    "CCCD": "대중음악",
    "EEEA": "복합",
    "EEEB": "서커스/마술",
    "BBBC": "무용",
    "BBBR": "대중무용",
    "KID":  "아동",
}

# ── 전국공연행사정보표준데이터(공공데이터포털) 시도 필터 ──
STANDARD_REGION_KEYWORDS = [
    "서울특별시", "부산광역시", "대구광역시", "인천광역시", "광주광역시",
    "대전광역시", "울산광역시", "세종특별자치시", "경기도",
    "강원특별자치도", "강원도", "충청북도", "충청남도",
    "전북특별자치도", "전라북도", "전라남도", "경상북도", "경상남도",
    "제주특별자치도"]

# ── 경로 ──
import os
from pathlib import Path

BASE_DIR    = Path(__file__).resolve().parent
DATA_DIR    = BASE_DIR / "data"        # SQLite DB
OUTPUT_DIR  = BASE_DIR / "output"      # 생성된 카드 이미지
POSTER_DIR  = OUTPUT_DIR / "posters"   # 포스터 원본 캐시
FONT_DIR    = BASE_DIR / "fonts"

DB_PATH = DATA_DIR / "articket.db"

for d in (DATA_DIR, OUTPUT_DIR, POSTER_DIR, FONT_DIR):
    d.mkdir(parents=True, exist_ok=True)

# ── 카드 디자인 ──
BRAND_NAME    = "아티켓 ARTICKET"
BRAND_URL     = "www.articket.kr"
CARD_W, CARD_H = 1080, 1440     # 공연 상세 카드 (3:4)
COVER_W, COVER_H = 1080, 1080   # 주간 요약 커버 (1:1)
ACCENT_COLOR  = (229, 57, 53)   # 포인트 컬러 — 원하는 브랜드 색으로 교체
DARK_COLOR    = (24, 24, 27)
GRAY_COLOR    = (120, 120, 128)
BG_COLOR      = (250, 250, 250)
