#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
아티켓 위클리 파이프라인용 SEO 파일 자동 생성 스크립트
==========================================================
하는 일: 블로그가 발행된 output/ 폴더를 훑어서
  1) sitemap.xml  (구글·네이버용 페이지 목록)
  2) rss.xml      (네이버 수집 빨라지는 피드)
  3) robots.txt   (검색로봇 안내문)
을 자동으로 만들어 준다.

쓰는 법 (sunday.yml 에서 build_blog.py 돌린 "다음 줄"에 한 줄 추가):
  python3 make_seo.py --root output --base https://www.articket.kr

그러면 output/ 안에 3개 파일이 생기고, 기존 gh-pages 배포 단계가
그대로 이 파일들을 사이트에 올려준다. (배포 설정 추가 수정 불필요)
"""
import argparse
import datetime
import os
import re
import unicodedata

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="output", help="배포 루트 폴더 (index.html 있는 곳)")
    ap.add_argument("--base", default="https://www.articket.kr", help="사이트 주소")
    ap.add_argument("--max-items", type=int, default=50, help="RSS에 넣을 최대 글 수")
    args = ap.parse_args()

    base = args.base.rstrip("/")
    today = datetime.date.today().isoformat()

    # 1) 루트 아래의 모든 .html 수집
    pages = []
    for dirpath, dirnames, filenames in os.walk(args.root):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        for fn in filenames:
            if not fn.lower().endswith(".html"):
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, args.root).replace(os.sep, "/")
            url = base + "/" + rel
            title = fn
            try:
                with open(full, encoding="utf-8", errors="replace") as f:
                    m = re.search(r"<title>(.*?)</title>", f.read(20000), re.S)
                if m:
                    title = unicodedata.normalize("NFC", m.group(1)).strip()
            except OSError:
                pass
            pages.append((url, title or rel))

    pages.sort(key=lambda p: p[0])
    # 홈(index.html)을 맨 앞으로
    pages.sort(key=lambda p: (not p[0].endswith("/index.html") and not p[0].endswith("index.html")))

    # 2) sitemap.xml
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url, _t in pages:
        sm.append("  <url><loc>%s</loc><lastmod>%s</lastmod></url>" % (url, today))
    sm.append("</urlset>")
    with open(os.path.join(args.root, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(sm) + "\n")

    # 3) rss.xml — 블로그 글(폴더의 하위 페이지)을 최대 max_items개
    posts = [(u, t) for u, t in pages if not u.endswith(("index.html", "/"))]
    posts = posts[-args.max_items:][::-1]  # 최신(파일명 역순)부터
    r = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<rss version="2.0"><channel>',
         '<title>아티켓 매거진 - 이번주 공연·전시 안내</title>',
         '<link>%s/</link>' % base,
         '<description>연극·뮤지컬·콘서트·전시, 지역별 이번주 공연을 소개합니다.</description>',
         '<language>ko</language>',
         '<lastBuildDate>%s</lastBuildDate>' % today]
    for u, t in posts:
        t = (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
              .replace("Page not found · GitHub Pages", ""))  # 404 제목 오염 방지
        r.append("<item><title>%s</title><link>%s</link><guid>%s</guid>"
                 "<pubDate>%s</pubDate></item>" % (t, u, u, today))
    r.append("</channel></rss>")
    with open(os.path.join(args.root, "rss.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(r) + "\n")

    # 4) robots.txt
    with open(os.path.join(args.root, "robots.txt"), "w", encoding="utf-8") as f:
        f.write("User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % base)

    print("make_seo.py: sitemap %d urls / rss %d items -> %s/" % (len(pages), len(posts), args.root))

if __name__ == "__main__":
    main()
