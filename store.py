# -*- coding: utf-8 -*-
"""SQLite 축적 저장소 — 매주 쌓이며 중복은 mt20id로 방지"""
import sqlite3
from datetime import datetime
from config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS performances (
    mt20id      TEXT PRIMARY KEY,        -- KOPIS 공연 고유 ID
    title       TEXT NOT NULL,
    region      TEXT,                    -- 부산 / 울산 / 경남
    genre_code  TEXT,
    genre       TEXT,
    start_date  TEXT,                    -- YYYY-MM-DD
    end_date    TEXT,
    venue       TEXT,
    poster      TEXT,                    -- 포스터 이미지 URL
    price       TEXT,
    runtime     TEXT,
    age         TEXT,
    cast_       TEXT,
    state       TEXT,                    -- 01 공연예정 / 02 공연중 / 03 공연완료
    source      TEXT DEFAULT 'kopis',    -- kopis | standard
    detail_url  TEXT,
    first_seen  TEXT,
    last_seen   TEXT
);
CREATE TABLE IF NOT EXISTS fetch_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_at TEXT, region TEXT, fetched INTEGER
);
"""

def conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.executescript(SCHEMA)
    return c

def upsert(rows):
    """rows: dict 리스트. 존재하면 갱신(일정변경 등), 없으면 추가."""
    c = conn()
    now = datetime.now().isoformat(timespec="seconds")
    added, updated = 0, 0
    for r in rows:
        r = dict(r)
        for k in ("title","region","genre_code","genre","start_date","end_date","venue",
                  "poster","price","runtime","age","cast_","state","source","detail_url"):
            r.setdefault(k, "")
        cur = c.execute("SELECT 1 FROM performances WHERE mt20id=?", (r["mt20id"],)).fetchone()
        r = dict(r, first_seen=now, last_seen=now)
        if cur:
            r["first_seen"] = c.execute(
                "SELECT first_seen FROM performances WHERE mt20id=?", (r["mt20id"],)
            ).fetchone()[0]
            c.execute("""UPDATE performances SET title=:title, region=:region,
                genre_code=:genre_code, genre=:genre, start_date=:start_date,
                end_date=:end_date, venue=:venue, poster=:poster, price=:price,
                runtime=:runtime, age=:age, cast_=NULLIF(:cast_,''), state=:state,
                last_seen=:last_seen
                WHERE mt20id=:mt20id""", r)
            updated += 1
        else:
            c.execute("""INSERT INTO performances (mt20id,title,region,genre_code,genre,
                start_date,end_date,venue,poster,price,runtime,age,cast_,state,source,
                detail_url,first_seen,last_seen)
                VALUES (:mt20id,:title,:region,:genre_code,:genre,:start_date,:end_date,
                :venue,:poster,:price,:runtime,:age,:cast_,:state,:source,:detail_url,
                :first_seen,:last_seen)""", r)
            added += 1
    c.commit(); c.close()
    return added, updated

def this_week(days_ahead=7, today=None):
    """오늘부터 N일 안에 시작하거나 진행 중인 공연"""
    from datetime import date, timedelta
    today = today or date.today()
    end = (today + timedelta(days=days_ahead)).isoformat()
    c = conn()
    rows = c.execute("""
        SELECT * FROM performances
        WHERE end_date >= ?
          AND start_date <= ?
          AND state != '03'
        ORDER BY start_date, region""", (today.isoformat(), end)).fetchall()
    c.close()
    return [dict(r) for r in rows]

def log(region, n):
    c = conn()
    c.execute("INSERT INTO fetch_log (run_at, region, fetched) VALUES (?,?,?)",
              (datetime.now().isoformat(timespec="seconds"), region, n))
    c.commit(); c.close()

def stats():
    c = conn()
    total = c.execute("SELECT COUNT(*) FROM performances").fetchone()[0]
    by_region = c.execute(
        "SELECT region, COUNT(*) n FROM performances GROUP BY region").fetchall()
    c.close()
    return total, {r["region"]: r["n"] for r in by_region}
