# -*- coding: utf-8 -*-
"""티스토리 자동 발행 (Open API)
A~Z 준비 과정은 README 6장. 토큰이 있으면 main.py blog 단계에서 호출됩니다.
"""
import os
import requests
from datetime import date, timedelta
from config import OUTPUT_DIR, BRAND_NAME, BRAND_URL

POST_URL = "https://www.tistory.com/apis/post/write"
ATTACH_URL = "https://www.tistory.com/apis/post/attach"


def _token():
    return os.environ.get("TISTORY_TOKEN")


def upload_image(path):
    """카드 이미지를 티스토리에 첨부 → 블로그 CDN URL 반환"""
    r = requests.post(ATTACH_URL, data={
        "access_token": _token(),
        "blogName": os.environ["TISTORY_BLOG"],   # 예: articket (티스토리 2차 주소)
    }, files={"uploadedfile": open(path, "rb")}, timeout=60)
    r.raise_for_status()
    return r.json()["url"]


def html_for(week_label, cover_path, cards):
    """주간 모음 글 1편의 HTML 본문"""
    parts = [f"<p>{week_label} 공연 소식입니다.<br/>"
             f"상세 정보는 <a href='https://{BRAND_URL}'>{BRAND_URL}</a> 에서 확인하세요.</p><hr/>"]
    if cover_path:
        cover_url = upload_image(cover_path)
        parts.insert(0, f'<p><img src="{cover_url}" alt="{week_label} 공연 모음" /></p>')
    for c in cards:
        url = upload_image(c) if _token() else str(c)
        title = c.stem.replace("card_", "").replace("_", "-")
        parts.append(f'<p><img src="{url}" alt="{title}" /></p>')
    parts.append(f"<p>#{week_label.replace('.', '_')} #부산공연 #울산공연 #공연정보 #아티켓</p>")
    return "\n".join(parts)


def post_weekly(week_label, cover_path, cards, category_id=None, tag="공연"):
    """주간 모음 글 1편 발행. 토큰 없으면 'draft'로 파일만 저장."""
    content = html_for(week_label, cover_path, cards)
    if not _token():
        out = OUTPUT_DIR / "tistory_draft.html"
        out.write_text(content, encoding="utf-8")
        print(f"  [tistory] 토큰 미설정 → 초안만 저장: {out.name}")
        return None
    data = {
        "access_token": _token(),
        "blogName": os.environ["TISTORY_BLOG"],
        "title": f"[{week_label}] 부산·울산·경남 공연 소식",
        "content": content,
        "tag": f"{tag},부산,울산,경남,뮤지컬,연극",
        "visibility": "3",          # 3 = 공개
        "published": "",
    }
    if category_id:
        data["category"] = category_id
    r = requests.post(POST_URL, data=data, timeout=60)
    r.raise_for_status()
    print(f"  [tistory] 발행 완료 → postId {r.json()['tistory']['postId']}")
    return r.json()["tistory"]["postId"]


def post_region(region, week_label, cards, tag="공연"):
    """지역별 포스팅 — 카드 여러 장을 한 편의 글에 앨범처럼 삽입"""
    content = html_for(week_label, None, cards)  # 커버 없이 카드만
    if not _token():
        out = OUTPUT_DIR / f"tistory_draft_{region}.html"
        out.write_text(content, encoding="utf-8")
        print(f"  [tistory] {region} 초안만 저장: {out.name}")
        return None
    data = {
        "access_token": _token(),
        "blogName": os.environ["TISTORY_BLOG"],
        "title": f"[{week_label}] {region} 공연 소식",
        "content": content,
        "tag": f"{tag},{region},공연정보,뮤지컬,연극,아티켓",
        "visibility": "3",
    }
    r = requests.post(POST_URL, data=data, timeout=60)
    r.raise_for_status()
    print(f"  [tistory] {region} 발행 완료 → postId {r.json()['tistory']['postId']}")
    return r.json()["tistory"]["postId"]
