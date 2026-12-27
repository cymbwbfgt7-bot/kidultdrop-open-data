#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KIDULT DROP 오픈 데이터셋 생성기 (gacha-spots-kr · releases)

원본(비공개 소스 트리)의 공개 데이터에서 개인정보·내부 ID·제휴 링크를 걷어내고
공개용 CSV + JSON을 만든다.

사용 예:
    python3 scripts/build_dataset.py \
        --stores ../../work/brickdrop/data/stores.json \
        --calendar ../../work/brickdrop/data/calendar.json \
        --out data

원본 키덜트드롭 공개 페이지:
    매장 지도  https://kidultdrop.com/spot/
    발매 캘린더 https://kidultdrop.com/cal/

이 스크립트는 `work/brickdrop/` 원본을 읽기만 하며 수정하지 않는다.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse

SITE = "https://kidultdrop.com/"
SPOT_PAGE = "https://kidultdrop.com/spot/"
CAL_PAGE = "https://kidultdrop.com/cal/"
LICENSE = "CC BY 4.0"
LICENSE_URL = "https://creativecommons.org/licenses/by/4.0/"
ATTRIBUTION = "KIDULT DROP (키덜트드롭), https://kidultdrop.com/"
VERSION = "1.0.0"
PUBLISHED = "2026-12-27"

SPOT_COLUMNS = [
    "name",
    "category",
    "categories",
    "region",
    "zone",
    "address",
    "hours",
    "latitude",
    "longitude",
    "map_url",
]
RELEASE_COLUMNS = [
    "title",
    "category",
    "release_date",
    "price_krw",
    "price_jpy",
    "note",
    "source_url",
]

# 보기 좋은 순서: 수도권 → 광역시 → 도
REGION_ORDER = [
    "서울", "부산", "대구", "인천", "광주", "대전", "울산", "세종",
    "경기", "강원", "충북", "충남", "전북", "전남", "경북", "경남", "제주",
]

CATEGORY_KO = {
    "figure": "피규어·프라모델",
    "gacha": "가챠·캡슐토이",
    "kuji": "쿠지(이치방쿠지)",
    "lego": "레고·블록",
    "card": "TCG·트레이딩카드",
    "game": "게임·보드게임·TCG 플레이스",
    "tech": "전자기기·PC·게임기",
}
CATEGORY_ORDER = ["figure", "gacha", "kuji", "lego", "card", "game", "tech"]


# --------------------------------------------------------------------------- #
# 정리 도우미
# --------------------------------------------------------------------------- #
def clean(value) -> str:
    """앞뒤 공백 제거. 문자열이 아니면 빈 문자열."""
    if value is None:
        return ""
    return str(value).strip()


def build_address(addr: str, place: str) -> str:
    """기본 주소 + 상세 위치(층·건물). 이미 주소에 들어 있으면 중복해서 붙이지 않는다."""
    addr = clean(addr)
    place = clean(place)
    if place and place not in addr:
        return f"{addr} {place}".strip()
    return addr


def normalize_map_url(url: str, name: str, lat: float, lng: float) -> str:
    """지도 링크를 정규화한다.

    - Google 지도(cid) 링크: 추적용 g_mp 파라미터를 떼고 cid만 남긴다.
    - Kakao 지도 링크: 매장명 부분을 URL 인코딩한다.
    - 링크가 비어 있는 매장: 위경도 기반 Google 지도 검색 링크로 채운다.
    """
    url = clean(url)
    if not url:
        return f"https://www.google.com/maps/search/?api=1&query={lat:.6f},{lng:.6f}"

    p = urlparse(url)
    host = p.netloc.lower()

    # Google 지도 cid 링크 → https://maps.google.com/?cid=<cid>
    if host in ("maps.google.com", "www.google.com", "google.com") and p.path in ("", "/", "/maps"):
        qs = parse_qs(p.query)
        cid = (qs.get("cid") or [None])[0]
        if cid and cid.isdigit():
            return f"https://maps.google.com/?cid={cid}"

    # Kakao 지도 링크: https://map.kakao.com/link/map/<이름>,<위도>,<경도>
    if host == "map.kakao.com" and p.path.startswith("/link/map/"):
        rest = p.path[len("/link/map/"):]
        parts = rest.rsplit(",", 2)
        if len(parts) == 3 and parts[1].replace(".", "", 1).replace("-", "", 1).isdigit() \
                and parts[2].replace(".", "", 1).replace("-", "", 1).isdigit():
            nm, la, ln = parts
            return f"https://map.kakao.com/link/map/{quote(nm, safe='')},{la},{ln}"

    # Kakao 플레이스 링크: http → https
    if host == "place.map.kakao.com":
        return "https://" + url.split("://", 1)[1]

    # 그 밖의 http(s) 링크는 그대로
    if url.startswith("http://") or url.startswith("https://"):
        return url

    return f"https://www.google.com/maps/search/?api=1&query={lat:.6f},{lng:.6f}"


def build_spots(stores_raw: list[dict], source_updated: str) -> tuple[list[dict], dict]:
    spots = []
    for s in stores_raw:
        name = clean(s.get("name"))
        lat = round(float(s["lat"]), 6)
        lng = round(float(s["lng"]), 6)

        cat = clean(s.get("cat"))
        cats = s.get("cats") or [cat]
        cats = [c for c in (clean(c) for c in cats) if c]
        if cat and cat not in cats:
            cats = [cat] + cats
        # 중복 없이, 공통 카테고리 순서로 정렬해 표현을 하나로 통일
        cats = [c for c in CATEGORY_ORDER if c in cats]
        if cat and cat not in cats:
            cats = [cat] + cats

        region = clean(s.get("region"))
        zone = clean(s.get("zone"))
        address = build_address(s.get("addr", ""), s.get("place", ""))
        hours = clean(s.get("hours"))
        map_url = normalize_map_url(s.get("url", ""), name, lat, lng)

        spots.append({
            "name": name,
            "category": cat,
            "categories": "|".join(cats),
            "region": region,
            "zone": zone,
            "address": address,
            "hours": hours,
            "latitude": lat,
            "longitude": lng,
            "map_url": map_url,
        })

    # 정렬: 시도(지정 순서) → 상권 → 매장명
    order = {r: i for i, r in enumerate(REGION_ORDER)}

    def sort_key(row: dict):
        return (order.get(row["region"], 99), row["region"], row["zone"], row["name"])

    spots.sort(key=sort_key)

    cat_counter = Counter()
    for row in spots:
        for c in row["categories"].split("|"):
            if c:
                cat_counter[c] += 1

    meta = {
        "name": "KIDULT DROP Open Data — Korea Kidult & Gacha Spots (전국 키덜트·가챠 오프라인 매장)",
        "description": (
            "대한민국 전국 키덜트 오프라인 매장(가챠·캡슐토이, 피규어·프라모델, 쿠지, 레고·블록, "
            "TCG·트레이딩카드, 게임, 전자기기)의 위치·카테고리·영업시간 데이터. "
            "주소·영업시간·위경도·카테고리·지도 링크만 담았고 전화번호·내부 ID·제휴 링크는 없다."
        ),
        "publisher": "KIDULT DROP (키덜트드롭)",
        "website": SITE,
        "source_page": SPOT_PAGE,
        "license": LICENSE,
        "license_url": LICENSE_URL,
        "attribution": ATTRIBUTION,
        "version": VERSION,
        "date_published": PUBLISHED,
        "source_updated": source_updated,
        "count": len(spots),
        "region_count": len({r["region"] for r in spots}),
        "zone_count": len({(r["region"], r["zone"]) for r in spots}),
        "category_counts": {k: cat_counter.get(k, 0) for k in CATEGORY_KO if cat_counter.get(k, 0)},
        "fields": {
            "name": "매장명",
            "category": "주력 카테고리 (figure | gacha | kuji | lego | card | game | tech)",
            "categories": "복수 취급 카테고리, '|' 구분 (항상 category 포함)",
            "region": "시·도 (17개)",
            "zone": "상권·권역 이름 (예: 홍대·연남·합정)",
            "address": "주소 (도로명/지번 + 층·건물 상세)",
            "hours": "영업시간 원문 (비어 있을 수 있음 · 방문 전 확인 권장)",
            "latitude": "위도 (WGS84)",
            "longitude": "경도 (WGS84)",
            "map_url": "지도 링크 (Google 지도 또는 Kakao 지도)",
        },
    }
    return spots, meta


def build_releases(cal_raw: list[dict], prefix: str, title: str, source_updated: str) -> tuple[list[dict], dict]:
    """캘린더 항목 중 release_date가 prefix(예: '2027' 또는 '2026-12')로 시작하는 것만 추린다."""
    rows = []
    for x in cal_raw:
        d = clean(x.get("d"))
        if not d.startswith(prefix):
            continue
        # 날짜 형식 검증: YYYY-MM 또는 YYYY-MM-DD
        if len(d) == 7:
            date.fromisoformat(d + "-01")
        elif len(d) == 10:
            date.fromisoformat(d)
        else:
            raise ValueError(f"알 수 없는 날짜 형식: {d!r} ({x.get('title')})")

        price_krw = x.get("priceKrw")
        price_jpy = x.get("yen")
        rows.append({
            "title": clean(x.get("title")),
            "category": clean(x.get("cat")),
            "release_date": d,
            "price_krw": int(price_krw) if price_krw is not None else None,
            "price_jpy": int(price_jpy) if price_jpy is not None else None,
            "note": clean(x.get("note")),
            "source_url": clean(x.get("src")) or None,
        })

    rows.sort(key=lambda r: (r["release_date"], r["category"], r["title"]))

    dates = sorted(r["release_date"] for r in rows)
    cats = Counter(r["category"] for r in rows)
    precision = Counter(len(r["release_date"]) for r in rows)

    meta = {
        "name": title,
        "description": (
            "홍대·성수 등 오프라인 매장이 아닌 '신제품 발매 일정' 데이터. "
            "레고·피규어·건프라·가챠·쿠지·게임·TCG 카드의 발매일·정가·공식 출처를 담았다. "
            "공식 출처 URL이 없는 항목은 source_url이 null이다."
        ),
        "publisher": "KIDULT DROP (키덜트드롭)",
        "website": SITE,
        "source_page": CAL_PAGE,
        "license": LICENSE,
        "license_url": LICENSE_URL,
        "attribution": ATTRIBUTION,
        "version": VERSION,
        "date_published": PUBLISHED,
        "source_updated": source_updated,
        "count": len(rows),
        "first_release_date": dates[0] if dates else None,
        "last_release_date": dates[-1] if dates else None,
        "category_counts": dict(sorted(cats.items())),
        "date_precision": {
            "day": precision.get(10, 0),
            "month": precision.get(7, 0),
        },
        "fields": {
            "title": "제품·작품 제목 (한국어 원문)",
            "category": "gacha | lego | figure | game | card",
            "release_date": "발매일 (KST). YYYY-MM-DD = 확정일, YYYY-MM = 월 단위(일정 미정)",
            "price_krw": "원화 정가 (정수, 원) · 없으면 null",
            "price_jpy": "엔화 정가 (정수, 엔) · 없으면 null (가챠·쿠지는 1회 가격)",
            "note": "정가 기준·피스 수·발매 정보 등 원문 메모",
            "source_url": "제조사·공식몰 출처 URL · 없으면 null (제휴 링크 아님)",
        },
    }
    return rows, meta


# --------------------------------------------------------------------------- #
# 쓰기
# --------------------------------------------------------------------------- #
def write_csv(path: Path, columns: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
        w.writerow(columns)
        for row in rows:
            w.writerow(["" if row.get(c) is None else row.get(c) for c in columns])


def write_json(path: Path, meta: dict, key: str, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as f:
        json.dump({"meta": meta, key: rows}, f, ensure_ascii=False, indent=2)
        f.write("\n")


def main() -> int:
    here = Path(__file__).resolve()
    repo_root = here.parents[1]                       # downloads/github-open-data-2026-12-27
    workspace = here.parents[3]                       # /workspace
    ap = argparse.ArgumentParser(description="KIDULT DROP 공개 데이터셋 생성기")
    ap.add_argument("--stores", default=str(workspace / "work/brickdrop/data/stores.json"))
    ap.add_argument("--calendar", default=str(workspace / "work/brickdrop/data/calendar.json"))
    ap.add_argument("--out", default=str(repo_root / "data"))
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    stores_doc = json.loads(Path(args.stores).read_text(encoding="utf-8"))
    cal_doc = json.loads(Path(args.calendar).read_text(encoding="utf-8"))

    stores_raw = stores_doc["stores"]
    cal_raw = cal_doc["cal"]
    stores_updated = clean(stores_doc.get("updated_at")) or PUBLISHED
    cal_updated = clean(cal_doc.get("updated")) or PUBLISHED

    spots, spots_meta = build_spots(stores_raw, stores_updated)
    write_csv(out / "gacha-spots-kr.csv", SPOT_COLUMNS, spots)
    write_json(out / "gacha-spots-kr.json", spots_meta, "spots", spots)

    r2027, m2027 = build_releases(
        cal_raw, "2027",
        "KIDULT DROP Open Data — 2027 Release Calendar (레고·피규어·가챠·쿠지·게임·카드)",
        cal_updated,
    )
    write_csv(out / "releases-2027.csv", RELEASE_COLUMNS, r2027)
    write_json(out / "releases-2027.json", m2027, "releases", r2027)

    r2026, m2026 = build_releases(
        cal_raw, "2026-12",
        "KIDULT DROP Open Data — December 2026 Releases (2026년 12월 발매 일정)",
        cal_updated,
    )
    write_csv(out / "releases-2026-12.csv", RELEASE_COLUMNS, r2026)
    write_json(out / "releases-2026-12.json", m2026, "releases", r2026)

    total = len(r2027) + len(r2026)
    print(f"spots                : {len(spots)} rows  ({spots_meta['region_count']} regions, "
          f"{spots_meta['zone_count']} zones)")
    print(f"releases-2027        : {len(r2027)} rows")
    print(f"releases-2026-12     : {len(r2026)} rows")
    print(f"releases total       : {total} rows  (calendar source: {len(cal_raw)})")
    if total != len(cal_raw):
        print("WARN: 캘린더 원본 건수와 내보낸 건수가 다릅니다.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
