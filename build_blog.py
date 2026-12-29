# -*- coding: utf-8 -*-
"""아티켓 잡지형 블로그 생성기 — GitHub Pages 정적 사이트
매주 파이프라인이 output/blog/ 를 새로 만든다.
- index.html                표지 (히어로 커버 + 지역별 하이라이트 + 지난 호 + 소개)
- blog/{주차}_{지역}.html    주간 지역 호 (카드 갤러리)
- posts.json                지난 호 인덱스 — Actions가 gh-pages 이전 아카이브와 병합해 축적
디자인: 잡지형 · 화이트 + 블루 + 옐로우 · 운영자 제공 아이콘(assets/icons/)
"""
import os, json, html, shutil
from pathlib import Path
from config import OUTPUT_DIR, BASE_DIR, BRAND_URL

ICON_DIR = BASE_DIR / "assets" / "icons"

# 운영자 커스텀 링크 오버라이드: {"PF308106": "https://예매페이지"} 형식
LINK_OVERRIDES = {}
_lo = BASE_DIR / "assets" / "link_overrides.json"
if _lo.exists():
    try:
        LINK_OVERRIDES = json.loads(_lo.read_text(encoding="utf-8"))
    except Exception:
        LINK_OVERRIDES = {}
BLOG_DIR = OUTPUT_DIR / "blog"
BLUE, BLUE_D, YELLOW, INK = "#1259a6", "#0a3d78", "#ffc107", "#182234"
NAV_ICONS = {"이번 호": "icon_8.png", "지난 호": "icon_11.png", "소개": "icon_7.png"}
REGION_ICON = {"부산": "icon_8.png", "울산": "icon_3.png", "경남": "icon_9.png"}
INTRO1 = "아티켓_ ART + Ticket을 결합한 단어."
INTRO2 = "감동에 재미를 결합시켜 드리겠습니다."

# 사업자 정보 — 표지·주간호 푸터에 공통 표시
BIZ = {
    "name": "토브컨설팅",
    "ceo": "서진희",
    "reg_no": "591-01-03534",
    "addr": "부산광역시 기장군 기장읍 대청로 49, 802호(대정르네상스빌)",
    "privacy": "박 하나냐 팀장",
    "tel": "010-3023-1028",
    "email": "peregrino1028@gmail.com",
}


def _biz_footer():
    return ('<div class="biz">'
            f'<span class="row"><b>{_e(BIZ["name"])}</b> · 대표 {_e(BIZ["ceo"])} · 사업자등록번호 {_e(BIZ["reg_no"])}</span>'
            f'<span class="row">{_e(BIZ["addr"])}</span>'
            f'<span class="row">개인정보보호 책임자: {_e(BIZ["privacy"])} · 광고·마케팅 문의: {_e(BIZ["tel"])} · '
            f'<a href="mailto:{_e(BIZ["email"])}">{_e(BIZ["email"])}</a></span>'
            '</div>')


def _e(s):
    return html.escape(str(s or ""))


def _css():
    return """
    * { box-sizing: border-box; }
    body { margin:0; background:#fff; color:#182234;
      font-family:'Malgun Gothic','Apple SD Gothic Neo','Noto Sans KR',sans-serif; line-height:1.75; }
    a { color:#0a3d78; text-decoration:none; }
    a:hover { text-decoration:underline; }
    .wrap { max-width:980px; margin:0 auto; padding:0 24px; }
    .masthead { border-bottom:3px double #0a3d78; }
    .masthead .wrap { display:flex; align-items:center; gap:14px; padding:18px 24px; }
    .masthead img { height:54px; }
    .masthead a.logo { display:inline-flex; line-height:0; }
    .wordmark { font-size:26px; font-weight:800; color:#0a3d78; letter-spacing:1px; }
    .wordmark small { color:#c79100; font-size:15px; font-weight:700; margin-left:6px; }
    .issue-date { margin-left:auto; font-size:13px; color:#667; }
    nav { background:#0a3d78; }
    nav .wrap { display:flex; gap:28px; padding:11px 24px; }
    nav a { color:#fff; font-weight:700; font-size:14px; display:flex; align-items:center; gap:7px; }
    nav img { height:20px; filter:brightness(0) invert(1); }
    .hero { padding:34px 0 8px; }
    .kicker { color:#0a3d78; font-weight:800; letter-spacing:2px; font-size:13px; }
    .kicker::before { content:''; display:inline-block; width:34px; height:5px; background:#ffc107;
      margin-right:10px; vertical-align:middle; }
    h1.headline { font-size:34px; line-height:1.35; margin:10px 0 6px; color:#182234; }
    .lede { border-left:5px solid #ffc107; padding-left:14px; color:#3a4658; font-size:15.5px; }
    .cover { width:100%; border:1px solid #e3e8ef; margin:18px 0 4px; }
    section.region { margin:40px 0 8px; }
    .region-head { display:flex; align-items:baseline; gap:12px; border-bottom:2px solid #182234; padding-bottom:8px; }
    .region-head img { height:30px; align-self:center; }
    .region-head h2 { font-size:24px; margin:0; color:#0a3d78; }
    .badge { background:#ffc107; color:#182234; font-weight:800; font-size:13px; padding:3px 10px; border-radius:14px; }
    .more { margin-left:auto; font-size:14px; }
    .regions-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:20px; margin:14px 0 4px; }
    .region-block { border:1px solid #e3e8ef; border-top:3px solid #ffc107; padding:12px 14px; background:#fff; margin:0; }
    .region-block .region-head { border-bottom:1px solid #dfe6ef; padding-bottom:6px; margin-bottom:10px; gap:8px; }
    .region-block .region-head h2 { font-size:17px; }
    .region-block .region-head img { height:22px; }
    .region-block .badge { font-size:11px; padding:2px 8px; }
    .region-block .grid { display:grid; grid-template-columns:1fr; gap:10px; margin-top:0; }
    .region-block .card .cap { font-size:11.5px; padding:5px 8px; }
    .region-block .empty { color:#8a95a5; font-size:12.5px; padding:8px 2px; }
    .region-block .more { font-size:12px; }
    @media (max-width:900px) { .regions-grid { grid-template-columns:repeat(2,1fr); } }
    @media (max-width:640px) { .regions-grid { grid-template-columns:1fr; } }
    .grid { display:grid; grid-template-columns:repeat(5,1fr); gap:8px 8px; margin-top:12px; }
    .grid .card .cap { font-size:10.5px; padding:5px 6px; }
    .card { border:1px solid #e3e8ef; background:#fff; }
    .card img { width:100%; display:block; }
    .card .cap { padding:8px 10px; font-size:13px; font-weight:700; }
    a.cardlink, figure.card a { display:block; }
    figure.card a:hover img { opacity:.85; }
    figure.card { margin:0; }
    ul.back { list-style:none; padding:0; margin:12px 0; }
    ul.back li { border-bottom:1px dotted #c9d2de; padding:9px 2px; display:flex; gap:10px; align-items:baseline; }
    ul.back .w { color:#0a3d78; font-weight:800; min-width:118px; }
    .about { background:#f4f7fb; border-top:4px solid #ffc107; margin-top:46px; padding:26px 0; }
    .about p { margin:4px 0; font-size:15.5px; }
    footer { padding:18px 0 34px; color:#7a8698; font-size:13px; }
    footer .biz { margin-top:10px; padding-top:12px; border-top:1px solid #e3e8ef; font-size:12px; line-height:1.75; color:#7a8698; }
    footer .biz .row { display:block; }
    footer .biz b { color:#4a5868; }
    .backlink { display:inline-block; margin:16px 0; font-weight:700; }
    @media (max-width:640px) { .grid { grid-template-columns:repeat(2,1fr); } h1.headline { font-size:25px; } }
    """


INDEX_URL = "https://www.articket.kr/output/blog/index.html"


def _masthead(week_label, prefix=""):
    # 로고를 누르면 항상 매거진 표지로 이동
    logo = (f'<a class="logo" href="{INDEX_URL}"><img src="{prefix}icons/icon_1.png" alt="ARTICKET"></a>'
            if (BLOG_DIR / "icons" / "icon_1.png").exists() else "")
    nav = "".join(f'<a href="#{anchor}"><img src="{prefix}icons/{icon}" alt="">{label}</a>'
                  for label, icon, anchor in
                  [("이번 호", NAV_ICONS["이번 호"], "thisweek"),
                   ("지난 호", NAV_ICONS["지난 호"], "archive"),
                   ("소개", NAV_ICONS["소개"], "about")])
    return f"""
    <div class="masthead"><div class="wrap">{logo}
      <div class="wordmark">ARTICKET<small>MAGAZINE</small></div>
      <div class="issue-date">{_e(week_label)} 호</div></div></div>
    <nav><div class="wrap">{nav}</div></nav>"""


def _post_page(region, week_label, plist, cards, out_path):
    # 주간호 페이지는 output/blog/blog/ 에 있으므로 output/까지 ../../ 로 올라가야 한다
    rel_cards = []
    for c in cards:
        p = Path(c)
        try:
            rel = p.relative_to(OUTPUT_DIR)
        except ValueError:
            continue
        rel_cards.append((f"../../{rel.as_posix()}", p.stem))
    cells = ""
    for (src_, cap), p in zip(rel_cards, cards):
        id_code = Path(src_).stem.rsplit("_", 1)[-1]
        link = LINK_OVERRIDES.get(id_code) or (
            f"https://kopis.or.kr/por/db/pblprfr/pblprfrView.do?mt20Id={id_code}"
            if id_code else None)
        img = f'<img src="{_e(src_)}" alt="{_e(cap)}" loading="lazy">'
        wrap = (f'<a href="{_e(link)}" target="_blank" rel="noopener">{img}</a>'
                if link else img)
        cells += (f'<figure class="card">{wrap}'
                  f'<figcaption class="cap">{_e(cap)}</figcaption></figure>')
    if not rel_cards:
        cells = "<p>카드 준비 중입니다.</p>"
    icon = REGION_ICON.get(region, "icon_8.png")
    out_path.write_text(f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_e(week_label)} {_e(region)} 공연 소식 — 아티켓</title><style>{_css()}</style></head>
<body>{_masthead(week_label, "../")}
<div class="wrap">
  <div class="hero">
    <div class="kicker">WEEKLY ISSUE · {_e(week_label)}</div>
    <h1 class="headline">{_e(region)} 공연 소식</h1>
    <div class="lede">{INTRO1}<br/>{INTRO2}</div>
  </div>
  <section class="region">
    <div class="region-head"><img src="../icons/{icon}" alt="">
      <h2>{_e(region)}</h2><span class="badge">{len(plist)}편</span>
      <span class="more"><a href="../index.html">← 표지로</a></span></div>
    <div class="grid">{cells}</div>
  </section>
  <a class="backlink" href="../index.html">← 이번 호 표지로 돌아가기</a>
</div>
<div class="about"><div class="wrap"><p><b>{INTRO1}</b></p><p>{INTRO2}</p>
<p>전체 일정·예매 정보는 <a href="https://{BRAND_URL}">{BRAND_URL}</a></p></div></div>
<footer><div class="wrap">© ARTICKET · {_e(week_label)}{_biz_footer()}</div></footer>
</body></html>""", encoding="utf-8")


def _index(posts, week_label, by_region, cards_by_region):
    region_order = ["경기", "서울", "부산", "경남", "인천", "경북", "대구", "충남", "전남", "전북", "충북", "강원", "대전", "광주", "울산", "제주", "세종"]
    ordered = list(region_order) + \
              [r for r in by_region if r not in region_order]
    sections = []
    for region in ordered:
        plist = by_region.get(region, [])
        cards = cards_by_region.get(region, [])[:1]   # 표지는 지역당 대표 포스터 1개만
        thumb_cells = []
        fname = f"{week_label.replace('.','').replace('~','-')}_{region}.html"
        region_href = "blog/" + fname
        has = len(plist) > 0
        for c in cards:
            p = Path(c)
            try:
                rel = p.relative_to(OUTPUT_DIR)
            except ValueError:
                continue
            img = f'<img src="../{rel.as_posix()}" alt="{_e(p.stem)}" loading="lazy">'
            if has:
                # 표지의 포스터는 공연 상세(KOPIS) 대신 해당 지역 주간호 페이지로 이동
                wrap = f'<a href="{_e(region_href)}">{img}</a>'
            else:
                id_code = p.stem.rsplit("_", 1)[-1]
                link = LINK_OVERRIDES.get(id_code) or (
                    f"https://kopis.or.kr/por/db/pblprfr/pblprfrView.do?mt20Id={id_code}"
                    if id_code else None)
                wrap = (f'<a href="{_e(link)}" target="_blank" rel="noopener">{img}</a>'
                        if link else img)
            thumb_cells.append(f'<figure class="card">{wrap}'
                               f'<figcaption class="cap">{_e(p.stem[:22])}</figcaption></figure>')
        icon = REGION_ICON.get(region, "icon_8.png")
        more = (f'<span class="more"><a href="blog/{_e(fname)}">전체 보기 →</a></span>'
                if has else '')
        cells = ''.join(thumb_cells) or '<div class="empty">이번 주 등록 공연이 없어요</div>'
        sections.append(f"""
    <section class="region region-block" id="region-{_e(region)}">
      <div class="region-head"><img src="icons/{icon}" alt="">
        <h2>{_e(region)}</h2><span class="badge">{len(plist)}편</span>{more}</div>
      <div class="grid">{cells}</div>
    </section>""")
    back = "".join(
        f'<li><span class="w">{_e(m["week"])}</span>'
        f'<a href="{_e(m["file"])}">{_e(m["region"])} 공연 소식</a>'
        f'<span style="color:#8a95a5;font-size:13px;">{_e(m.get("count",""))}편</span></li>'
        for m in posts if m["week"] != week_label)
    BLOG_DIR.joinpath("index.html").write_text(f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>아티켓 매거진 — {_e(week_label)}</title><style>{_css()}</style></head>
<body>{_masthead(week_label)}
<div class="wrap">
  <div class="hero" id="thisweek">
    <div class="kicker">WEEKLY ISSUE · {_e(week_label)}</div>
    <h1 class="headline">이번 주, 무대 위의 감동을 카드로 전합니다</h1>
    <div class="lede">{INTRO1}<br/>{INTRO2}</div>
    <img class="cover" src="../cover_this_week.png" alt="{_e(week_label)} 공연 모음 커버">
  </div>
  <div class="regions-grid">{''.join(sections)}</div>
  <section class="region" id="archive">
    <div class="region-head"><h2>지난 호</h2><span class="badge">BACK ISSUES</span></div>
    <ul class="back">{back or '<li><span class="w">-</span>첫 호입니다. 매주 일요일에 새 호가 발행됩니다.</li>'}</ul>
  </section>
</div>
<div class="about"><div class="wrap" id="about"><p><b>{INTRO1}</b></p><p>{INTRO2}</p>
<p>전체 일정·예매 정보는 <a href="https://{BRAND_URL}">{BRAND_URL}</a></p></div></div>
<footer><div class="wrap">© ARTICKET · 이 매거진은 매주 일요일 자동 발행됩니다.{_biz_footer()}</div></footer>
</body></html>""", encoding="utf-8")


def build(rows, week_label, cards_by_region=None):
    cards_by_region = cards_by_region or {}
    if ICON_DIR.exists():
        (BLOG_DIR / "icons").mkdir(parents=True, exist_ok=True)
        for p in ICON_DIR.glob("*.png"):
            shutil.copy(p, BLOG_DIR / "icons" / p.name)
    blog_sub = BLOG_DIR / "blog"
    blog_sub.mkdir(parents=True, exist_ok=True)
    week_key = week_label.replace(".", "").replace("~", "-")

    prev_dir = os.environ.get("BLOG_PREV_DIR")
    posts = []
    if prev_dir and Path(prev_dir, "posts.json").exists():
        try:
            prev_posts = json.loads(Path(prev_dir, "posts.json").read_text(encoding="utf-8"))
        except Exception:
            prev_posts = []
        for m in prev_posts:
            src = Path(prev_dir, Path(m["file"]).name)
            if src.exists():
                shutil.copy(src, blog_sub / Path(m["file"]).name)
                posts.append(m)

    have = {(m["week"], m["region"]) for m in posts}
    by_region = {}
    for r in rows:
        by_region.setdefault(r.get("region") or "기타", []).append(r)
    region_order = ["경기", "서울", "부산", "경남", "인천", "경북", "대구", "충남", "전남", "전북", "충북", "강원", "대전", "광주", "울산", "제주", "세종"]     # 표시 순서 고정
    regions = [r for r in region_order if r in by_region] + \
              [r for r in by_region if r not in region_order]
    for region in regions:
        plist = by_region[region]
        if (week_label, region) in have:
            continue
        fname = f"{week_key}_{region}.html"
        _post_page(region, week_label, plist, cards_by_region.get(region, []), blog_sub / fname)
        posts.append({"week": week_label, "region": region, "file": f"blog/{fname}",
                      "count": len(plist)})
    region_order = ["경기", "서울", "부산", "경남", "인천", "경북", "대구", "충남", "전남", "전북", "충북", "강원", "대전", "광주", "울산", "제주", "세종"]
    posts.sort(key=lambda m: (m["week"],
        region_order.index(m["region"]) if m["region"] in region_order else 99,
        m["region"]))
    (BLOG_DIR / "posts.json").write_text(
        json.dumps(posts, ensure_ascii=False, indent=1), encoding="utf-8")
    _index(posts, week_label, by_region, cards_by_region)
    print(f"  [blog] 매거진 생성: 표지 1 + 주간호 {len(by_region)}편 "
          f"(누적 {len(posts)}편) → output/blog/")
