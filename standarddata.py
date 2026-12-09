# -*- coding: utf-8 -*-
"""전국공연행사정보표준데이터(공공데이터포털) 보완 수집
KOPIS에 없는 소극장·대학공연·지자체 공연을 메웁니다.
- 데이터셋: https://www.data.go.kr/data/15013106/standard.do
- 활용신청 후 본인의 서비스 키를 DATA_API_KEY 환경변수로 넣으세요.
- ⚠️ 갱신주기가 1년 단위인 점을 감안해, KOPIS에 이미 있는 공연은
  제목+장소 유사도로 제외합니다(중복 방지).
"""
import os
import re
import requests
from difflib import SequenceMatcher
from datetime import date, timedelta
from config import STANDARD_REGION_KEYWORDS

ENDPOINT = ("https://apis.data.go.kr/B553881/PublicPerformance"
            "/getPublicPerformanceList")   # 신청 후 나온 실제 서비스 URL로 확인·교체


def _norm(s):
    return re.sub(r"\s+", "", (s or "").lower())


def _similar(a, b):
    return SequenceMatcher(None, _norm(a), _norm(b)).ratio()


def fetch(existing_titles_venues, window_days=42):
    """existing_titles_venues: [(제목, 장소), ...] — KOPIS에서 수집한 것"""
    key = os.environ.get("DATA_API_KEY")
    if not key:
        print("  [standard] DATA_API_KEY 미설정 → 건너뜀 (README 5장 참고)")
        return []
    today = date.today()
    rows, page = [], 1
    seen = set()
    while page <= 10:
        try:
            r = requests.get(ENDPOINT, params={
                "serviceKey": key,
                "pageNo": page, "numOfRows": 100,
                "resultType": "json",
            }, timeout=30)
            r.raise_for_status()
        except Exception as e:
            print(f"  [standard] 호출 실패({e}) — ENDPOINT를 신청서의 실제 URL로 교체하세요")
            break
        body = r.json().get("response", {}).get("body", {})
        items = body.get("items") or []
        if isinstance(items, dict):
            items = items.get("item", [])
        if not items:
            break
        for it in items:
            title = (it.get("제목") or it.get("title") or "").strip()
            place = (it.get("장소") or it.get("place") or "").strip()
            region_field = (it.get("시도") or it.get("sido") or "")
            if not any(k in region_field for k in STANDARD_REGION_KEYWORDS):
                continue
            # 기간 필터: 개최 시작일이 조회 기간과 겹치는지
            start = (it.get("개최시작일시") or "")[:10].replace(".", "-")
            end = (it.get("개최종료일시") or "")[:10].replace(".", "-")
            if end and end < today.isoformat():
                continue
            if start and start > (today + timedelta(days=window_days)).isoformat():
                continue
            # 중복 제거: KOPIS에 같은 제목+비슷한 장소가 있으면 건너뜀
            if any(_similar(title, t) > 0.85 and _similar(place, v) > 0.6
                   for t, v in existing_titles_venues):
                continue
            uid = "STD-" + re.sub(r"\W", "-", _norm(title))[:40] + "-" + _norm(place)[:20]
            if uid in seen:
                continue
            seen.add(uid)
            rows.append({
                "mt20id": uid,
                "title": title,
                "region": next(k for k in ("부산", "울산", "경남")
                               if k in {"부산광역시": "부산", "울산광역시": "울산",
                                        "경상남도": "경남"}.get(region_field, "")),
                "genre_code": "", "genre": "공연/행사",
                "start_date": start, "end_date": end,
                "venue": place,
                "poster": (it.get("포스터") or it.get("poster") or ""),
                "price": "무료" if (it.get("무료여부") in ("Y", "무료")) else (it.get("요금") or ""),
                "runtime": "", "age": (it.get("연령") or ""),
                "cast_": "", "state": "01", "source": "standard",
                "detail_url": (it.get("홈페이지주소") or it.get("homepage") or ""),
            })
        total = int(body.get("totalCount") or 0)
        if page * 100 >= total:
            break
        page += 1
    print(f"  [standard] 보완 수집 {len(rows)}건")
    return rows
