# -*- coding: utf-8 -*-
"""아티켓 매거진 - 검색 노출 파일 자동 생성 (sitemap / RSS / robots / 루트 안내)"""
import datetime
import html
import os
import re
from urllib.parse import quote

OUT = "output"
BASE = "https://www.articket.kr"
today = datetime.date.today().isoformat()

pages = []
for dirpath, dirnames, filenames in os.walk(OUT):
    dirnames[:] = [d for d in dirnames if not d.startswith(".")]
    for fn in filenames:
        if not fn.lower().endswith(".html"):
            continue
        full = os.path.join(dirpath, fn)
        rel = os.path.relpath(full, OUT).replace(os.sep, "/")
        url = BASE + "/output/" + quote(rel)
        title = fn
        try:
            with open(full, encoding="utf-8", errors="replace") as f:
                head = f.read(20000)
            m = re.search(r"<title>(.*?)</title>", head, re.S)
            if m:
                title = m.group(1).strip()
        except OSError:
            pass
        if "Page not found" in title:
            continue
        pages.append((url, title))

pages.sort()

sm = ['<?xml version="1.0" encoding="UTF-8"?>',
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u, t in pages:
    sm.append("  <url><loc>%s</loc><lastmod>%s</lastmod></url>" % (u, today))
sm.append("</urlset>")
with open("sitemap.xml", "w", encoding="utf-8") as f:
    f.write("\n".join(sm) + "\n")

posts = [(u, t) for u, t in pages if not u.endswith("index.html")]
rss = ['<?xml version="1.0" encoding="UTF-8"?>', '<rss version="2.0"><channel>',
       '<title>아티켓 매거진 - 이번주 공연·전시 안내</title>',
       '<link>%s/output/blog/index.html</link>' % BASE,
       '<description>연극·뮤지컬·콘서트·전시, 지역별 이번주 공연을 소개합니다.</description>',
       '<language>ko</language>', '<lastBuildDate>%s</lastBuildDate>' % today]
for u, t in posts[-50:][::-1]:
    rss.append('<item><title>%s</title><link>%s</link><guid>%s</guid>'
               '<pubDate>%s</pubDate></item>' % (html.escape(t), u, u, today))
rss.append("</channel></rss>")
with open("rss.xml", "w", encoding="utf-8") as f:
    f.write("\n".join(rss) + "\n")

with open("robots.txt", "w", encoding="utf-8") as f:
    f.write("User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % BASE)

if not os.path.exists("index.html"):
    with open("index.html", "w", encoding="utf-8") as f:
        f.write('<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">'
                '<meta http-equiv="refresh" content="0; url=/output/blog/index.html">'
                '<title>아티켓 ARTICKET</title></head>'
                '<body><p>아티켓 매거진으로 이동합니다...</p></body></html>')

print("SEO 파일 생성 완료: sitemap %d urls / rss %d items" % (len(pages), len(posts)))
