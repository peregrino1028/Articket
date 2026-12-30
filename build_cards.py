import os
# -*- coding: utf-8 -*-
"""공연 상세 카드 + 주간 커버 이미지 생성 (Pillow)
폰트: fonts/ 폴더에 NotoSansKR 또는 Pretendard .ttf/.otf를 넣어두면 사용.
없으면 시스템 Noto Sans CJK KR을 찾습니다.
"""
import re
import requests
from datetime import date, timedelta
from PIL import Image, ImageDraw, ImageFont
from config import (OUTPUT_DIR, POSTER_DIR, FONT_DIR, BRAND_NAME, BRAND_URL,
                    CARD_W, CARD_H, COVER_W, COVER_H, ACCENT_COLOR, DARK_COLOR,
                    GRAY_COLOR, BG_COLOR)

FONT_CANDIDATES = [
    FONT_DIR / "NotoSansKR.ttf",
    FONT_DIR / "NotoSansKR[wght].ttf",
    FONT_DIR / "Pretendard-Regular.ttf",
    FONT_DIR / "NotoSansKR-Regular.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
]


def _font_path():
    for p in FONT_CANDIDATES:
        if os.path.exists(str(p)):
            return str(p)
    raise FileNotFoundError(
        "한글 폰트를 찾을 수 없습니다. README의 '폰트 준비' 단계를 따라하세요.")


def font(size, bold=False):
    f = ImageFont.truetype(_font_path(), size)
    try:
        f.set_variation_by_axes([700 if bold else 400])
    except Exception:
        pass
    return f


def _wrap(draw, text, max_w, fnt):
    lines, line = [], ""
    for ch in text:
        if draw.textlength(line + ch, font=fnt) <= max_w:
            line += ch
        else:
            lines.append(line); line = ch
    if line:
        lines.append(line)
    return lines


def _fetch(url):
    """KOPIS WAF는 python-requests UA를 차단 → curl로 내려받기"""
    import subprocess
    r = subprocess.run(["curl", "-sSL", "-m", "60", "-A",
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 Chrome/126.0 Safari/537.36",
                        url], capture_output=True)
    return r.stdout if (r.returncode == 0 and len(r.stdout) > 1000) else None


def download_poster(url):
    """포스터 다운로드(캐시) → PIL Image, 실패 시 회색 대체 이미지"""
    if not url:
        return Image.new("RGB", (720, 960), (224, 224, 224))
    name = url.split("/")[-1]
    path = POSTER_DIR / name
    if not path.exists():
        data = _fetch(url)
        if data:
            path.write_bytes(data)
    if path.exists():
        try:
            return Image.open(path).convert("RGB")
        except Exception:
            pass
    return Image.new("RGB", (720, 960), (224, 224, 224))


def _load_logo():
    """assets/logo.png (투명 배경) — 없으면 None"""
    p = FONT_DIR.parent / "assets" / "logo.png"
    if not p.exists():
        return None
    try:
        return Image.open(p).convert("RGBA")
    except Exception:
        return None


def build_card(p, subdir=None):
    """공연 1건의 상세 카드 (1080x1440)"""
    card = Image.new("RGB", (CARD_W, CARD_H), BG_COLOR)
    d = ImageDraw.Draw(card)

    # 상단 포스터 밴드 (가운데 정렬, 좌우 여백)
    M = 48
    poster = download_poster(p.get("poster", ""))
    band_h = 620
    ratio = band_h / poster.height
    pw = int(poster.width * ratio)
    if pw > CARD_W - 2 * M:
        pw = CARD_W - 2 * M
        poster = poster.resize((pw, int(poster.height * (pw / poster.width))))
    else:
        poster = poster.resize((pw, band_h))
    card.paste(poster, ((CARD_W - pw) // 2, M))

    y = M + band_h + 44

    # 지역 태그
    tag = p.get("region", "")
    tag_f = font(34, bold=True)
    tw = d.textlength(tag, font=tag_f)
    d.rounded_rectangle([M, y, M + tw + 36, y + 56], 28, fill=ACCENT_COLOR)
    d.text((M + 18, y + 8), tag, font=tag_f, fill="white")
    y += 92

    # 제목 (최대 3줄)
    tf = font(56, bold=True)
    lines = _wrap(d, p.get("title", ""), CARD_W - 2 * M, tf)[:3]
    for ln in lines:
        d.text((M, y), ln, font=tf, fill=DARK_COLOR)
        y += 72
    y += 16

    # 정보 라인
    info = font(38)
    items = [
        ("기간", f"{p.get('start_date','')} ~ {p.get('end_date','')}"),
        ("장소", p.get("venue", "")),
        ("장르", p.get("genre", "")),
    ]
    if p.get("price"):
        items.append(("가격", p["price"][:40]))
    if p.get("age"):
        items.append(("관람", p["age"]))
    for k, v in items:
        if not v:
            continue
        d.text((M, y), k, font=font(34, bold=True), fill=ACCENT_COLOR)
        vlines = _wrap(d, v, CARD_W - 2 * M - 150, info)[:2]
        d.text((M + 150, y), vlines[0], font=info, fill=DARK_COLOR)
        y += 54
        if len(vlines) > 1:
            d.text((M + 150, y), vlines[1], font=info, fill=DARK_COLOR)
            y += 54
    y = CARD_H - 110

    # 푸터
    d.line([(M, y - 24), (CARD_W - M, y - 24)], fill=(220, 220, 220), width=2)
    url_f = font(34)
    bx = url_f.getbbox(BRAND_URL)          # www.articket.kr 텍스트의 실제 높이
    lh = bx[3] - bx[1]
    logo = _load_logo()
    if logo:
        lw = max(1, int(logo.width * (lh / logo.height)))
        logo_r = logo.resize((lw, lh))
        card.paste(logo_r, (M, y + 6 + bx[1]), logo_r)
    else:
        d.text((M, y), BRAND_NAME, font=font(36, bold=True), fill=DARK_COLOR)
    d.text((CARD_W - M - d.textlength(BRAND_URL, font=url_f), y + 6),
           BRAND_URL, font=url_f, fill=GRAY_COLOR)
    out_dir = OUTPUT_DIR / subdir if subdir else OUTPUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    # 파일명 규칙: 공연시작일_제목_ID.png  → 파일탐색기/앨범에서 날짜순 자동 정렬
    safe_title = re.sub(r'[\\/:*?"<>|\s]+', '_', p.get("title", ""))[:24].strip("_")
    out = out_dir / (f"{p.get('start_date') or '9999-99-99'}_{safe_title}"
                     f"_{p['mt20id'].replace('-', '')}.png")
    card.save(out, quality=95)
    return out


def build_cover(performances, week_label):
    """주간 요약 커버 (1080x1080) — 타이틀 최대 10개"""
    cover = Image.new("RGB", (COVER_W, COVER_H), BG_COLOR)
    d = ImageDraw.Draw(cover)
    M = 64
    d.rounded_rectangle([M, M, COVER_W - M, 300], 36, fill=ACCENT_COLOR)
    d.text((M + 48, M + 42), f"{week_label} 공연 모음", font=font(58, bold=True), fill="white")
    d.text((M + 48, M + 140), f"{BRAND_NAME} · {BRAND_URL}",
           font=font(34), fill=(255, 235, 235))

    y = 360
    body = font(38)
    bold = font(38, bold=True)
    for p in performances[:10]:
        d.rounded_rectangle([M, y, M + 14, y + 52], 6, fill=ACCENT_COLOR)
        title = p.get("title", "")
        max_tw = COVER_W - 2 * M - 190 - d.textlength(p.get("region", ""), font=body)
        if d.textlength(title, font=bold) > max_tw:
            while title and d.textlength(title + "…", font=bold) > max_tw:
                title = title[:-1]
            title += "…"
        d.text((M + 40, y + 4), title, font=bold, fill=DARK_COLOR)
        d.text((COVER_W - M - d.textlength(p.get("region", ""), font=body), y + 10),
               p.get("region", ""), font=body, fill=GRAY_COLOR)
        y += 66
    if len(performances) > 10:
        d.text((M, y + 12), f"외 {len(performances) - 10}편 — 채널 소식 전체 보기",
               font=font(34), fill=GRAY_COLOR)
    out = OUTPUT_DIR / "cover_this_week.png"
    cover.save(out, quality=95)
    return out


def build_all(performances, week_label=None):
    """전체 카드 + 커버 생성 (지역별 하위폴더로 자동 분류)"""
    week_label = week_label or f"{date.today().strftime('%m.%d')}~{(date.today() + timedelta(days=6)).strftime('%m.%d')}"
    cards = []
    for p in performances:
        cards.append(build_card(p, subdir=p.get("region") or "기타"))
    cover = build_cover(performances, week_label)
    return cover, cards

# --- autofallback (sunday.yml 추가분) ---
import glob as _gf
import os as _of
def _font_path():
    for _p in ('fonts/NanumGothic.ttf', 'fonts/NanumGothicBold.ttf'):
        if _of.path.exists(_p):
            return _p
    _c = [f for f in _gf.glob('/usr/share/fonts/**/*', recursive=True) + _gf.glob('fonts/*')
          if f.lower().endswith(('.ttf', '.ttc', '.otf'))
          and any(k in f.lower() for k in ('nanum', 'cjk', 'korean'))]
    if not _c:
        raise FileNotFoundError('한글 폰트를 찾을 수 없습니다.')
    _reg = [f for f in _c if 'bold' not in f.lower()] or _c
    return _reg[0]
