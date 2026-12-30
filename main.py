# -*- coding: utf-8 -*-
"""아티켓 주간 파이프라인 오케스트레이터
사용:
  python main.py fetch    # KOPIS+표준데이터 → DB 축적
  python main.py cards    # DB → 카드/커버 이미지 생성
  python main.py blog     # 티스토리 발행 (토큰 설정 시)
  python main.py all      # fetch → cards → blog
"""
import sys
from datetime import date, timedelta
import config
import store
import kopis
import standarddata
import build_cards
import build_blog

week_label = (f"{date.today().strftime('%m.%d')}~"
              f"{(date.today() + timedelta(days=6)).strftime('%m.%d')}")


def step_fetch():
    all_rows = []
    for region in config.REGIONS:
        try:
            rows = kopis.fetch_region(region)
            print(f"  [kopis] {region}: {len(rows)}건")
            store.log(region, len(rows))
            all_rows += rows
        except Exception as e:
            print(f"  [kopis] {region} 실패: {e}")
    added, updated = store.upsert(all_rows)
    print(f"  [db] 신규 {added}건 / 갱신 {updated}건 / 누적 {store.stats()[0]}건")

    # KOPIS에 없는 공연 보완 (표준데이터)
    existing = [(r["title"], r["venue"]) for r in store.this_week(60)]
    std = standarddata.fetch(existing)
    if std:
        store.upsert(std)


def group_by_region(rows):
    by_region = {}
    for r in rows:
        by_region.setdefault(r.get("region") or "기타", []).append(r)
    return by_region


def step_cards():
    rows = store.this_week(7)
    print(f"  [cards] 이번 주 대상 {len(rows)}건")
    if not rows:
        print("  [cards] 대상 없음 — 종료")
        return
    cover = build_cards.build_cover(rows, week_label)
    cards_by_region = {}
    for region, plist in group_by_region(rows).items():
        cards = [build_cards.build_card(p, subdir=region) for p in plist]
        cards_by_region[region] = cards
        print(f"  [cards] {region}: 카드 {len(cards)}장 → output/{region}/")
        if len(cards) > 40:
            print(f"  ⚠️ {region} 카드가 40장을 넘습니다 — 채널 소식 첨부 한도(40장)라"
                  f" output/{region}/에서 최신 40장만 골라 올리거나, 소식을 2편으로 나눠 올리세요")
    print(f"  [cards] 커버 1장 → output/cover_this_week.png")
    try:
        build_blog.build(rows, week_label, cards_by_region)
    except Exception as e:
        print(f"  [blog] 생성 실패(파이프라인은 계속): {e}")


def step_blog():
    """지역별 포스팅: 부산 1편 + 울산 1편 + 경남 1편 (각 글에 해당 지역 카드 앨범)"""
    rows = store.this_week(7)
    if not rows:
        return
    import post_tistory
    for region, plist in group_by_region(rows).items():
        cards = [build_cards.build_card(p, subdir=region) for p in plist]
        post_tistory.post_region(region, week_label, cards)


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "all"
    print(f"아티켓 파이프라인: {step} ({week_label})")
    {"fetch": step_fetch, "cards": step_cards,
     "blog": step_blog}.get(step, lambda: (step_fetch(), step_cards(), step_blog()))()
    print("완료")
