# -*- coding: utf-8 -*-
"""티스토리 '반자동 발행 꾸러미' 생성기

티스토리 Open API가 2024년 2월 공식 종료되어(notice.tistory.com/2664)
API 자동 발행은 불가능 → 대신 매주 일요일 파이프라인이 지역별 글 HTML을
output/티스토리/ 에 만들어 둡니다. 운영자는 artifact를 내려받아
티스토리 에디터 [HTML 모드]에 붙여넣고 [완료]만 누르면 발행 끝.

이미지는 GitHub Pages 공개 URL(src)로 삽입되므로 별도 업로드가 필요 없습니다.
"""
import os
from urllib.parse import quote
from config import OUTPUT_DIR, BRAND_NAME, BRAND_URL

BUNDLE_DIR = OUTPUT_DIR / "티스토리"

REGION_TAGS = {
    "부산":  "#부산공연 #부산뮤지컬 #부산문화",
    "울산":  "#울산공연 #울산뮤지컬 #울산문화",
    "경남":  "#창원공연 #김해공연 #경남문화",
}


def _pages_base():
    # 저장소 이름을 바꾸면 GitHub Secrets의 GITHUB_PAGES_BASE 로 덮어쓸 수 있습니다.
    return os.environ.get(
        "GITHUB_PAGES_BASE",
        "https://peregrino1028.github.io/Articket").rstrip("/")


def _pages_url(card_path):
    """카드 로컬 경로 → GitHub Pages 공개 URL (한글/괄호 percent-encoding)"""
    rel = card_path.relative_to(OUTPUT_DIR).as_posix()
    return f"{_pages_base()}/output/" + quote(rel)


def bundle_for(region, week_label, cards):
    """지역 1개 분량의 티스토리 글 HTML (이미지는 Pages URL 핫링크)"""
    parts = [
        f"<p><b>{week_label} {region} 공연 소식</b> — "
        f"아티켓이 이번 주 {region} 공연을 한눈에 보기 쉽게 카드로 정리했습니다.<br/>"
        f"전체 일정·예매 정보는 <a href='https://{BRAND_URL}'>{BRAND_URL}</a> 에서!</p><hr/>",
    ]
    for c in cards:
        url = _pages_url(Path(c))
        alt = Path(c).stem
        parts.append(f'<p><img src="{url}" alt="{alt}" /></p>')
    parts.append(
        "<hr/><p>이번 주 공연 카드는 카카오톡 채널 <b>아티켓 ARTICKET</b> "
        "소식에서도 만나볼 수 있어요 🎭<br/>"
        f"{REGION_TAGS.get(region, '')} #{week_label.replace('.', '_')} #공연정보 #아티켓</p>")
    return "\n".join(parts)


from pathlib import Path  # noqa: E402  (위 f-string 에서 Path 사용)


def post_region(region, week_label, cards, tag="공연"):
    """지역별 꾸러미 1편 생성 → output/티스토리/[주간] {region} 공연 소식.html"""
    BUNDLE_DIR.mkdir(parents=True, exist_ok=True)
    out = BUNDLE_DIR / f"[{week_label}] {region} 공연 소식.html"
    out.write_text(bundle_for(region, week_label, cards), encoding="utf-8")
    print(f"  [bundle] {region} 꾸러미 저장: {out.name}")
    return out


def post_weekly(week_label, cover_path, cards, category_id=None, tag="공연"):
    """(호환용) 전체 모음 꾸러미 1편 생성"""
    BUNDLE_DIR.mkdir(parents=True, exist_ok=True)
    out = BUNDLE_DIR / f"[{week_label}] 전체 공연 소식.html"
    out.write_text(bundle_for("부산·울산·경남", week_label, cards), encoding="utf-8")
    print(f"  [bundle] 전체 꾸러미 저장: {out.name}")
    return out
