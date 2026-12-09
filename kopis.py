# -*- coding: utf-8 -*-
"""KOPIS 오픈API 클라이언트 — 공연목록 + 공연상세
API 신청: https://kopis.or.kr/por/cs/openapi/openApiInfo.do (무료, 승인까지 1~수일)
"""
import os
import xml.etree.ElementTree as ET
import requests
from datetime import date, timedelta
from config import REGIONS, GENRES

BASE = "https://kopis.or.kr/openApi/restful"
KEY = os.environ.get("KOPIS_SERVICE_KEY", "")  # 실사용 시 반드시 설정
# KOPIS 방화벽이 python-requests UA를 차단하므로 브라우저 UA로 요청해야 함
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
           "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"}


def _get(url, params, extra=None):
    """KOPIS 방화벽이 python-requests의 UA/TLS를 차단하므로 curl로 요청."""
    import subprocess
    from urllib.parse import urlencode
    q = dict(params)
    if extra:
        q.update(extra)
    full = f"{url}?{urlencode(q)}"
    p = subprocess.run(["curl", "-sS", "-m", "30", full], capture_output=True)
    if p.returncode != 0:
        raise RuntimeError("curl 실패: " + p.stderr.decode(errors="ignore")[:200])
    body = p.stdout
    if b"Request Blocked" in body or b"400 Bad Request" in body:
        raise RuntimeError("KOPIS 차단: " + body[:200].decode(errors="ignore"))
    return ET.fromstring(body)


def fetch_region(region_name, window_days=42):
    """한 지역의 공연 목록+상세를 dict 리스트로 반환.
    prfstate 필터로 실패하면(일부 환경/해외 IP에서 400 보고) 필터 없이 재시도."""


def fetch_region(region_name, window_days=42):
    """한 지역의 앞으로 window_days 안에 있는 공연 목록+상세를 dict 리스트로 반환"""
    sig = REGIONS[region_name]["signgucode"]
    today = date.today()
    params = {
        "service": KEY,
        "stdate":  today.strftime("%Y%m%d"),
        "eddate":  (today + timedelta(days=window_days)).strftime("%Y%m%d"),
        "cpage": 1, "rows": 100,
        "signgucode": sig,
        # prfstate=01,02(콤마)는 API가 returncode 99로 거절 → 코드에서 필터링
    }
    rows, page = [], 1
    while True:
        params["cpage"] = page
        root = _get(f"{BASE}/pblprfr", params)
        items = root.findall("db")          # 응답 구조: <dbs><db>…</db></dbs>
        if not items:
            break
        for it in items:
            st = (it.findtext("prfstate") or "").strip()
            if st in ("03", "공연완료"):    # 완료만 제외(코드/한글/빈값 모두 대응)
                continue
            mt20id = (it.findtext("mt20id") or "").strip()
            detail = _fetch_detail(mt20id)          # 상세 1회 호출
            rows.append({
                "mt20id":     mt20id,
                "title":      (it.findtext("prfnm") or "").strip(),
                "region":     region_name,
                "genre_code": (it.findtext("genrenm") or ""),
                "genre":      GENRES.get(it.findtext("genrenm"), it.findtext("genrenm")),
                "start_date": _fmt(it.findtext("prfpdfrom")),
                "end_date":   _fmt(it.findtext("prfpdto")),
                "venue":      (it.findtext("fcltynm") or "").strip(),
                "poster":     (it.findtext("poster") or "").strip(),
                "price":      detail.get("pcseguidance", ""),
                "runtime":    detail.get("prfruntime", ""),
                "age":        detail.get("prfage", ""),
                "cast_":      detail.get("prfcast", ""),
                "state":      (it.findtext("prfstate") or "").strip(),
                "source":     "kopis",
                "detail_url": f"https://www.kopis.or.kr/por/db/pblprfr/prf_view.do?mt20id={mt20id}",
            })
        total = int(root.findtext(".//totalcount") or 0)
        if page * 100 >= total:
            break
        page += 1
    return rows


def _fetch_detail(mt20id):
    """공연상세 (가격/시간/연령/출연) — 실패 시 빈 값으로 계속"""
    try:
        root = _get(f"{BASE}/pblprfr/{mt20id}", {"service": KEY})
        node = root.find("db")
        return {child.tag: (child.text or "").strip() for child in node}
    except Exception:
        return {}


def _fmt(s):
    """YYYY.MM.DD → YYYY-MM-DD"""
    s = (s or "").strip()
    if len(s) == 10 and "." in s:
        return s.replace(".", "-")
    return s
