#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""validate_dataset.py — KIDULT DROP 공개 데이터셋 자동 검증기

검증 항목
  1. 파일 존재·UTF-8·CSV 헤더·JSON 구조
  2. CSV ↔ JSON 내용 일치 및 건수 일치
  3. 필수값·허용값(카테고리·지역·날짜 형식·가격)
  4. 위경도 범위(대한민국) 및 지도 링크와 좌표 일치
  5. 중복 행 0 (전체 행 중복 + 자연키 중복)
  6. 제휴·추적 링크 0 (호스트 화이트리스트 + 금지 토큰 + 쿼리 파라미터 검사)
  7. 개인정보 0 (전화번호·이메일·주민번호·카드번호 패턴, 개인정보성 컬럼 부재)
  8. README·CITATION.cff·LICENSE 문서 요건
  9. (선택) 원본 소스와의 교차 대조 — --source 로 원본 경로를 주면 실행

사용:
    python3 validate_dataset.py
    python3 validate_dataset.py --source ../../work/brickdrop/data
    python3 validate_dataset.py --report-json /tmp/report.json --report-txt /tmp/report.txt

종료 코드: 오류 0건이면 0, 1건 이상이면 1.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

REPO_ROOT = Path(__file__).resolve().parent
DATA_DIR = REPO_ROOT / "data"

# --------------------------------------------------------------------------- #
# 스키마 / 허용 목록 (build_dataset.py와 동일하게 유지)
# --------------------------------------------------------------------------- #
SPOT_COLUMNS = [
    "name", "category", "categories", "region", "zone",
    "address", "hours", "latitude", "longitude", "map_url",
]
RELEASE_COLUMNS = [
    "title", "category", "release_date", "price_krw", "price_jpy", "note", "source_url",
]

SPOT_JSON_KEYS = set(SPOT_COLUMNS)
RELEASE_JSON_KEYS = set(RELEASE_COLUMNS)

ALLOWED_SPOT_CATEGORIES = {"figure", "gacha", "kuji", "lego", "card", "game", "tech"}
ALLOWED_REGIONS = {
    "서울", "부산", "대구", "인천", "광주", "대전", "울산", "세종",
    "경기", "강원", "충북", "충남", "전북", "전남", "경북", "경남", "제주",
}
ALLOWED_RELEASE_CATEGORIES = {"gacha", "lego", "figure", "game", "card"}

ALLOWED_MAP_HOSTS = {
    "maps.google.com", "www.google.com", "google.com",
    "map.kakao.com", "place.map.kakao.com",
}
ALLOWED_SOURCE_HOSTS = {
    "www.lego.com",
    "1kuji.com",
    "tamashiiweb.com",
    "bandai-hobby.net",
    "store.steampowered.com",
    "gashapon.jp",
    "www.bandaispirits.co.jp",
    "www.nintendo.com",
    "www.onepiece-cardgame.com",
    "www.sylvanianfamilies.com",
}

ALLOWED_META_HOSTS = {"kidultdrop.com", "www.kidultdrop.com", "creativecommons.org"}

# 대한민국 영역(제주·독도 포함) — 위도 33~39, 경도 124~132
LAT_MIN, LAT_MAX = 33.0, 39.0
LNG_MIN, LNG_MAX = 124.0, 132.0

# 제휴·추적 링크 금지 토큰 (소문자 비교)
FORBIDDEN_TOKENS = [
    "lpweb", "naver.me", "lptag", "bitl.bz", "coupa.ng", "coupang",
    "adpick", "linkprice", "linksynergy", "shareasale", "impact.com",
    "brandconnect", "ads-partners", "utm_", "g_mp", "gclid", "fbclid",
]

# 개인정보성 컬럼(있으면 오류)
PII_FIELD_NAMES = {"tel", "phone", "mobile", "email", "owner", "contact", "kakao_id", "id", "user_id"}

PHONE_RE = re.compile(r"(?<![\d.])(?:0\d{1,2})[-. ]\d{3,4}[-. ]\d{4}(?!\d)")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
RRN_RE = re.compile(r"(?<!\d)\d{6}-\d{7}(?!\d)")
CARD_RE = re.compile(r"(?<!\d)\d{4}[- ]\d{4}[- ]\d{4}[- ]\d{4}(?!\d)")

DATE_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])(-(0[1-9]|[12]\d|3[01]))?$")

# 스냅샷(2026-12-27) 기준 기대 건수 — 데이터가 갱신되면 갱신한다.
EXPECTED_COUNTS = {
    "spots": 1030,
    "releases_2027": 382,
    "releases_2026_12": 115,
    "releases_total": 497,
}


class Report:
    def __init__(self) -> None:
        self.checks: list[dict] = []
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def check(self, cid: str, ok: bool, detail: str = "") -> bool:
        self.checks.append({"id": cid, "ok": bool(ok), "detail": detail})
        if not ok:
            self.errors.append(f"[{cid}] {detail}")
        return bool(ok)

    def warn(self, cid: str, detail: str) -> None:
        self.warnings.append(f"[{cid}] {detail}")

    @property
    def passed(self) -> int:
        return sum(1 for c in self.checks if c["ok"])

    @property
    def failed(self) -> int:
        return sum(1 for c in self.checks if not c["ok"])


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def has_bom(path: Path) -> bool:
    return path.read_bytes()[:3] == b"\xef\xbb\xbf"


def load_csv(path: Path, rep: Report, cid: str) -> tuple[list[str], list[dict]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        rows = list(reader)
    header = rows[0] if rows else []
    records = []
    for r in rows[1:]:
        if len(r) != len(header):
            rep.check(f"{cid}.csv_columns", False, f"CSV 열 개수 불일치: {len(r)} != {len(header)}")
            continue
        records.append(dict(zip(header, r)))
    return header, records


def parse_iso_date(s: str) -> date | None:
    try:
        if len(s) == 7:
            return date.fromisoformat(s + "-01")
        return date.fromisoformat(s)
    except ValueError:
        return None


# --------------------------------------------------------------------------- #
def validate_spots(rep: Report) -> tuple[list[dict], list[dict]]:
    csv_path = DATA_DIR / "gacha-spots-kr.csv"
    json_path = DATA_DIR / "gacha-spots-kr.json"

    header, csv_rows = load_csv(csv_path, rep, "spots")
    rep.check("spots.csv_header", header == SPOT_COLUMNS,
              f"CSV 헤더: {header if header != SPOT_COLUMNS else '기대값과 일치'}")
    doc = json.loads(read_text(json_path))
    rep.check("spots.json_shape", isinstance(doc, dict) and set(doc.keys()) == {"meta", "spots"},
              f"JSON 최상위 키: {sorted(doc.keys()) if isinstance(doc, dict) else type(doc).__name__}")
    meta, rows = doc["meta"], doc["spots"]

    # 메타·건수
    rep.check("spots.meta.count", meta.get("count") == len(rows) == len(csv_rows),
              f"meta.count={meta.get('count')} json={len(rows)} csv={len(csv_rows)}")
    rep.check("spots.expected_count", len(rows) == EXPECTED_COUNTS["spots"],
              f"스냅샷 기대 {EXPECTED_COUNTS['spots']}건 / 실제 {len(rows)}건")
    for key in ("license_url", "attribution", "version", "date_published"):
        rep.check(f"spots.meta.{key}", bool(meta.get(key)), f"meta.{key} 누락")
    rep.check("spots.meta.license", meta.get("license") == "CC BY 4.0", f"license={meta.get('license')!r}")
    rep.check("spots.meta.website", meta.get("website") == "https://kidultdrop.com/", f"website={meta.get('website')!r}")
    rep.check("spots.meta.source_page", meta.get("source_page") == "https://kidultdrop.com/spot/",
              f"source_page={meta.get('source_page')!r}")

    bad_keys = [k for k in SPOT_JSON_KEYS if any(set(r.keys()) != SPOT_JSON_KEYS for r in rows[:1])]
    rep.check("spots.json_keys", not bad_keys and all(set(r.keys()) == SPOT_JSON_KEYS for r in rows),
              "JSON 스팟 객체 키가 스키마와 다름")
    rep.check("spots.no_pii_fields",
              not (SPOT_JSON_KEYS & PII_FIELD_NAMES) and not (set(header) & PII_FIELD_NAMES),
              f"개인정보성 컬럼 존재: {(SPOT_JSON_KEYS | set(header)) & PII_FIELD_NAMES}")

    # CSV ↔ JSON 일치
    mismatches = 0
    for i, (c, j) in enumerate(zip(csv_rows, rows)):
        for col in SPOT_COLUMNS:
            cv, jv = c.get(col, ""), j.get(col)
            if col in ("latitude", "longitude"):
                try:
                    same = abs(float(cv) - float(jv)) <= 1e-9
                except (TypeError, ValueError):
                    same = False
            else:
                same = cv == ("" if jv is None else str(jv))
            if not same:
                mismatches += 1
                if mismatches <= 5:
                    rep.warn("spots.csv_json_mismatch", f"행 {i} '{col}': csv={cv!r} json={jv!r}")
    rep.check("spots.csv_json_equal", len(csv_rows) == len(rows) and mismatches == 0,
              f"CSV↔JSON 불일치 {mismatches}건")

    # 값 검증
    bad_cat, bad_region, bad_coord, bad_addr, bad_hours, bad_map = [], [], [], [], [], []
    for i, r in enumerate(rows):
        if r["category"] not in ALLOWED_SPOT_CATEGORIES:
            bad_cat.append((i, r["category"]))
        cats = [c for c in str(r["categories"]).split("|") if c]
        if not cats or r["category"] not in cats or any(c not in ALLOWED_SPOT_CATEGORIES for c in cats) \
                or len(set(cats)) != len(cats):
            bad_cat.append((i, r["categories"]))
        if r["region"] not in ALLOWED_REGIONS:
            bad_region.append((i, r["region"]))
        lat, lng = r["latitude"], r["longitude"]
        try:
            lat_f, lng_f = float(lat), float(lng)
            ok = LAT_MIN <= lat_f <= LAT_MAX and LNG_MIN <= lng_f <= LNG_MAX
            ok = ok and isinstance(lat, (int, float)) and isinstance(lng, (int, float))
        except (TypeError, ValueError):
            lat_f = lng_f = None
            ok = False
        if not ok:
            bad_coord.append((i, lat, lng))
        if not str(r["name"]).strip() or not str(r["zone"]).strip() or not str(r["address"]).strip():
            bad_addr.append((i, r["name"]))
        if not isinstance(r["hours"], str):
            bad_hours.append(i)
        mu = str(r["map_url"])
        if not valid_map_url(mu, lat_f, lng_f):
            bad_map.append((i, mu[:100]))

    rep.check("spots.category", not bad_cat, f"잘못된 카테고리 {len(bad_cat)}건 {bad_cat[:5]}")
    rep.check("spots.region", not bad_region, f"잘못된 지역 {len(bad_region)}건 {bad_region[:5]}")
    rep.check("spots.coordinates", not bad_coord, f"위경도 범위 벗어남 {len(bad_coord)}건 {bad_coord[:5]}")
    rep.check("spots.required_text", not bad_addr, f"이름·상권·주소 누락 {len(bad_addr)}건 {bad_addr[:5]}")
    rep.check("spots.hours_type", not bad_hours, f"hours 타입 오류 {len(bad_hours)}건")
    rep.check("spots.map_url", not bad_map, f"지도 링크 오류 {len(bad_map)}건 {bad_map[:5]}")

    # 메타 집계 일치
    region_counts = Counter(r["region"] for r in rows)
    zone_counts = Counter((r["region"], r["zone"]) for r in rows)
    cat_counts = Counter()
    for r in rows:
        for c in str(r["categories"]).split("|"):
            if c:
                cat_counts[c] += 1
    rep.check("spots.meta.region_count", meta.get("region_count") == len(region_counts),
              f"meta.region_count={meta.get('region_count')} 실제={len(region_counts)}")
    rep.check("spots.meta.zone_count", meta.get("zone_count") == len(zone_counts),
              f"meta.zone_count={meta.get('zone_count')} 실제={len(zone_counts)}")
    rep.check("spots.meta.category_counts", meta.get("category_counts") == dict(cat_counts),
              f"meta.category_counts 불일치: {meta.get('category_counts')} vs {dict(cat_counts)}")

    # 중복
    full = Counter(json.dumps(r, ensure_ascii=False, sort_keys=True) for r in rows)
    dup_full = [k for k, v in full.items() if v > 1]
    rep.check("spots.duplicate_rows", not dup_full, f"전체 행 중복 {len(dup_full)}건")
    key_counter = Counter((r["name"], r["address"]) for r in rows)
    dup_key = [k for k, v in key_counter.items() if v > 1]
    rep.check("spots.duplicate_key", not dup_key, f"(매장명, 주소) 중복 {len(dup_key)}건 {dup_key[:5]}")
    coord_counter = Counter((r["name"], round(r["latitude"], 5), round(r["longitude"], 5)) for r in rows)
    dup_coord = [k for k, v in coord_counter.items() if v > 1]
    rep.check("spots.duplicate_coord", not dup_coord, f"(매장명, 좌표) 중복 {len(dup_coord)}건 {dup_coord[:5]}")
    return rows, csv_rows


def valid_map_url(url: str, lat: float | None, lng: float | None) -> bool:
    if not isinstance(url, str) or not url.startswith("https://"):
        return False
    p = urlparse(url)
    host = p.netloc.lower()
    if host not in ALLOWED_MAP_HOSTS:
        return False
    if any(t in url.lower() for t in FORBIDDEN_TOKENS):
        return False
    qs = parse_qs(p.query, keep_blank_values=True)
    qkeys = set(qs.keys())

    if host == "maps.google.com":
        # https://maps.google.com/?cid=<숫자> 만 허용
        if p.path not in ("", "/"):
            return False
        cid = (qs.get("cid") or [""])[0]
        return qkeys == {"cid"} and cid.isdigit()

    if host in ("www.google.com", "google.com"):
        # https://www.google.com/maps/search/?api=1&query=<lat>,<lng>
        if p.path != "/maps/search/" or qkeys != {"api", "query"}:
            return False
        try:
            la, ln = qs["query"][0].split(",")
            return abs(float(la) - lat) <= 1e-4 and abs(float(ln) - lng) <= 1e-4
        except (ValueError, AttributeError, TypeError):
            return False

    if host == "map.kakao.com":
        if not p.path.startswith("/link/map/"):
            return False
        rest = unquote(p.path[len("/link/map/"):])
        parts = rest.rsplit(",", 2)
        if len(parts) != 3 or not parts[0]:
            return False
        try:
            return abs(float(parts[1]) - lat) <= 1e-4 and abs(float(parts[2]) - lng) <= 1e-4
        except (ValueError, TypeError):
            return False

    if host == "place.map.kakao.com":
        return bool(re.fullmatch(r"/\d+", p.path)) and not p.query

    return False


def validate_releases(rep: Report) -> tuple[list[dict], list[dict]]:
    out = []
    for fname, prefix in (("releases-2027", "2027"), ("releases-2026-12", "2026-12")):
        csv_path = DATA_DIR / f"{fname}.csv"
        json_path = DATA_DIR / f"{fname}.json"

        header, csv_rows = load_csv(csv_path, rep, fname)
        rep.check(f"{fname}.csv_header", header == RELEASE_COLUMNS,
                  f"CSV 헤더 불일치: {header if header != RELEASE_COLUMNS else 'OK'}")
        doc = json.loads(read_text(json_path))
        rep.check(f"{fname}.json_shape",
                  isinstance(doc, dict) and set(doc.keys()) == {"meta", "releases"},
                  f"JSON 최상위 키: {sorted(doc.keys()) if isinstance(doc, dict) else type(doc).__name__}")
        meta, rows = doc["meta"], doc["releases"]

        rep.check(f"{fname}.meta.count", meta.get("count") == len(rows) == len(csv_rows),
                  f"meta.count={meta.get('count')} json={len(rows)} csv={len(csv_rows)}")
        key = "releases_2027" if prefix == "2027" else "releases_2026_12"
        rep.check(f"{fname}.expected_count", len(rows) == EXPECTED_COUNTS[key],
                  f"스냅샷 기대 {EXPECTED_COUNTS[key]}건 / 실제 {len(rows)}건")
        for mkey in ("license_url", "attribution", "version", "date_published"):
            rep.check(f"{fname}.meta.{mkey}", bool(meta.get(mkey)), f"meta.{mkey} 누락")
        rep.check(f"{fname}.meta.license", meta.get("license") == "CC BY 4.0", f"license={meta.get('license')!r}")
        rep.check(f"{fname}.meta.website", meta.get("website") == "https://kidultdrop.com/", f"website={meta.get('website')!r}")
        rep.check(f"{fname}.meta.source_page", meta.get("source_page") == "https://kidultdrop.com/cal/",
                  f"source_page={meta.get('source_page')!r}")
        rep.check(f"{fname}.json_keys", all(set(r.keys()) == RELEASE_JSON_KEYS for r in rows),
                  "JSON 릴리스 객체 키가 스키마와 다름")

        mismatches = 0
        for i, (c, j) in enumerate(zip(csv_rows, rows)):
            for col in RELEASE_COLUMNS:
                cv, jv = c.get(col, ""), j.get(col)
                if col in ("price_krw", "price_jpy"):
                    try:
                        cnum = int(cv) if cv != "" else None
                    except ValueError:
                        cnum = "NaN"
                    same = cnum == jv
                else:
                    same = cv == ("" if jv is None else str(jv))
                if not same:
                    mismatches += 1
                    if mismatches <= 5:
                        rep.warn(f"{fname}.csv_json_mismatch", f"행 {i} '{col}': csv={cv!r} json={jv!r}")
        rep.check(f"{fname}.csv_json_equal", len(csv_rows) == len(rows) and mismatches == 0,
                  f"CSV↔JSON 불일치 {mismatches}건")

        bad_date, bad_cat, bad_price, bad_src, bad_title = [], [], [], [], []
        for i, r in enumerate(rows):
            d = str(r["release_date"])
            if not DATE_RE.match(d) or parse_iso_date(d) is None or not d.startswith(prefix):
                bad_date.append((i, d))
            if r["category"] not in ALLOWED_RELEASE_CATEGORIES:
                bad_cat.append((i, r["category"]))
            if not str(r["title"]).strip():
                bad_title.append(i)
            for pk in ("price_krw", "price_jpy"):
                v = r[pk]
                if v is not None and (not isinstance(v, int) or isinstance(v, bool) or not (0 < v <= 50_000_000)):
                    bad_price.append((i, pk, v))
            su = r["source_url"]
            if su is not None and not valid_source_url(su):
                bad_src.append((i, str(su)[:120]))

        rep.check(f"{fname}.release_date", not bad_date, f"날짜 형식·범위 오류 {len(bad_date)}건 {bad_date[:5]}")
        rep.check(f"{fname}.category", not bad_cat, f"카테고리 오류 {len(bad_cat)}건 {bad_cat[:5]}")
        rep.check(f"{fname}.title", not bad_title, f"제목 누락 {len(bad_title)}건")
        rep.check(f"{fname}.price", not bad_price, f"가격 값 오류 {len(bad_price)}건 {bad_price[:5]}")
        rep.check(f"{fname}.source_url", not bad_src, f"공식 출처 URL 오류 {len(bad_src)}건 {bad_src[:5]}")

        # 메타 집계
        cats = Counter(r["category"] for r in rows)
        rep.check(f"{fname}.meta.category_counts", meta.get("category_counts") == dict(sorted(cats.items())),
                  f"category_counts {meta.get('category_counts')} vs {dict(sorted(cats.items()))}")
        prec = Counter(len(r["release_date"]) for r in rows)
        rep.check(f"{fname}.meta.date_precision",
                  meta.get("date_precision") == {"day": prec.get(10, 0), "month": prec.get(7, 0)},
                  f"date_precision {meta.get('date_precision')} vs day={prec.get(10,0)} month={prec.get(7,0)}")
        dates = sorted(r["release_date"] for r in rows)
        if dates:
            rep.check(f"{fname}.meta.date_range",
                      meta.get("first_release_date") == dates[0] and meta.get("last_release_date") == dates[-1],
                      f"date_range {meta.get('first_release_date')}~{meta.get('last_release_date')} vs {dates[0]}~{dates[-1]}")

        # 중복
        full = Counter(json.dumps(r, ensure_ascii=False, sort_keys=True) for r in rows)
        dup_full = [k for k, v in full.items() if v > 1]
        rep.check(f"{fname}.duplicate_rows", not dup_full, f"전체 행 중복 {len(dup_full)}건")
        kc = Counter((r["title"], r["release_date"], r["category"]) for r in rows)
        dup_key = [k for k, v in kc.items() if v > 1]
        rep.check(f"{fname}.duplicate_key", not dup_key, f"(제목, 날짜, 카테고리) 중복 {len(dup_key)}건 {dup_key[:5]}")

        out.append(rows)
    return out[0], out[1]


def valid_source_url(url: str) -> bool:
    if not isinstance(url, str) or not url.startswith("https://"):
        return False
    p = urlparse(url)
    host = p.netloc.lower()
    if host not in ALLOWED_SOURCE_HOSTS:
        return False
    if any(t in url.lower() for t in FORBIDDEN_TOKENS):
        return False
    qs = parse_qs(p.query, keep_blank_values=True)
    allowed_q = {"gashapon.jp": {"jan_code"}, "www.sylvanianfamilies.com": {"product_id"}}
    return set(qs.keys()) <= allowed_q.get(host, set())


def scan_text_safety(rep: Report) -> None:
    """원문 텍스트 전체에서 제휴·추적 토큰과 개인정보 패턴을 검사한다."""
    data_files = sorted(DATA_DIR.glob("*"))
    all_text = "".join(p.read_text(encoding="utf-8") for p in data_files)

    # 1) 금지 토큰
    low = all_text.lower()
    hits = {t: low.count(t) for t in FORBIDDEN_TOKENS if t in low}
    rep.check("safety.forbidden_tokens", not hits, f"제휴·추적 토큰 발견: {hits}")

    # 2) http(비보안) 링크 0
    rep.check("safety.https_only", "http://" not in low, f"http:// 링크 {low.count('http://')}건")

    # 3) 개인정보 패턴
    phones = PHONE_RE.findall(all_text)
    emails = EMAIL_RE.findall(all_text)
    rrns = RRN_RE.findall(all_text)
    cards = CARD_RE.findall(all_text)
    rep.check("safety.pii_phone", not phones, f"전화번호 패턴 {len(phones)}건")
    rep.check("safety.pii_email", not emails, f"이메일 패턴 {len(emails)}건")
    rep.check("safety.pii_rrn", not rrns, f"주민번호 패턴 {len(rrns)}건")
    rep.check("safety.pii_card", not cards, f"카드번호 패턴 {len(cards)}건")

    # 4) 모든 URL 호스트가 허용목록 안
    urls = re.findall(r"https?://[^\s\"',<>\\)]+", all_text)
    bad_hosts = Counter()
    for u in urls:
        host = urlparse(u).netloc.lower()
        if host not in ALLOWED_MAP_HOSTS and host not in ALLOWED_SOURCE_HOSTS and host not in ALLOWED_META_HOSTS:
            bad_hosts[host] += 1
    rep.check("safety.url_hosts", not bad_hosts, f"허용 밖 URL 호스트: {dict(bad_hosts)}")


def validate_docs(rep: Report) -> None:
    for name in ("README.md", "LICENSE", "CITATION.cff", "validate_dataset.py"):
        p = REPO_ROOT / name
        rep.check(f"docs.{name}", p.is_file() and p.stat().st_size > 0, f"{name} 없음/빈 파일")

    readme = read_text(REPO_ROOT / "README.md") if (REPO_ROOT / "README.md").is_file() else ""
    for needle, cid in (
        ("https://kidultdrop.com/", "docs.readme.site"),
        ("https://kidultdrop.com/spot/", "docs.readme.spot"),
        ("https://kidultdrop.com/cal/", "docs.readme.cal"),
        ("https://kidultdrop.com/zone/", "docs.readme.zone"),
        ("CC BY 4.0", "docs.readme.license"),
        (".ics", "docs.readme.ics"),
        ("CITATION.cff", "docs.readme.citation"),
        ("gacha-spots-kr.csv", "docs.readme.spots_file"),
        ("releases-2027.csv", "docs.readme.releases_file"),
        ("1,030", "docs.readme.count_spots"),
        ("382", "docs.readme.count_2027"),
        ("497", "docs.readme.count_total"),
    ):
        rep.check(cid, needle in readme, f"README에 '{needle}' 없음")

    # README에 금지 토큰(제휴 도메인)이 들어가지 않아야 한다
    low = readme.lower()
    hits = [t for t in FORBIDDEN_TOKENS if t in low]
    rep.check("docs.readme.no_affiliate_tokens", not hits, f"README에 금지 토큰: {hits}")

    # llms.txt (LLM용 요약 인덱스)
    llms_path = REPO_ROOT / "llms.txt"
    llms = read_text(llms_path) if llms_path.is_file() else ""
    rep.check("docs.llms_txt", bool(llms) and all(x in llms for x in (
        "https://kidultdrop.com/", "https://kidultdrop.com/spot/", "https://kidultdrop.com/cal/",
        "gacha-spots-kr.csv", "releases-2027.csv",
    )), "llms.txt 누락 또는 필수 링크 누락")

    # LICENSE
    lic = read_text(REPO_ROOT / "LICENSE") if (REPO_ROOT / "LICENSE").is_file() else ""
    rep.check("docs.license_cc_by_4", "Attribution 4.0 International" in lic and "creativecommons.org/licenses/by/4.0" in lic,
              "LICENSE에 CC BY 4.0 법문 없음")

    # CITATION.cff
    cff_path = REPO_ROOT / "CITATION.cff"
    if cff_path.is_file():
        cff_text = read_text(cff_path)
        try:
            import yaml  # type: ignore
            cff = yaml.safe_load(cff_text)
        except Exception:  # PyYAML 미설치 환경: 최소 키 검사로 대체
            cff = None
        if isinstance(cff, dict):
            rep.check("docs.citation_cff_version", str(cff.get("cff-version")) == "1.2.0",
                      f"cff-version={cff.get('cff-version')!r}")
            rep.check("docs.citation_cff_required",
                      all(k in cff for k in ("message", "title", "authors", "license", "type", "version")),
                      "CITATION.cff 필수 키 누락")
            rep.check("docs.citation_cff_license", "CC-BY-4.0" in str(cff.get("license")),
                      f"license={cff.get('license')!r}")
            rep.check("docs.citation_cff_url", cff.get("url") == "https://kidultdrop.com/",
                      f"url={cff.get('url')!r}")
        else:
            rep.check("docs.citation_cff_parse", "cff-version:" in cff_text and "CC-BY-4.0" in cff_text,
                      "CITATION.cff 파싱 불가(YAML) 또는 키 누락")


def cross_check_source(rep: Report, source: Path, spots: list[dict], r2027: list[dict], r2026: list[dict]) -> None:
    stores_p = source / "stores.json"
    cal_p = source / "calendar.json"
    if not stores_p.is_file() or not cal_p.is_file():
        rep.warn("source.missing", f"원본 소스 없음: {source}")
        return
    stores = json.loads(read_text(stores_p))["stores"]
    cal = json.loads(read_text(cal_p))["cal"]

    rep.check("source.spots_count", len(stores) == len(spots), f"원본 {len(stores)} vs 데이터셋 {len(spots)}")
    sk = Counter((s["name"].strip(), round(float(s["lat"]), 6), round(float(s["lng"]), 6)) for s in stores)
    dk = Counter((s["name"], round(s["latitude"], 6), round(s["longitude"], 6)) for s in spots)
    rep.check("source.spots_key_match", sk == dk, "원본↔데이터셋 (매장명, 좌표) 불일치")

    # 주소·영업시간 보존 확인
    addr_map = {(s["name"], round(float(s["lat"]), 6)): s for s in stores}
    addr_bad = 0
    for s in spots:
        src = addr_map.get((s["name"], round(s["latitude"], 6)))
        if not src:
            continue
        a = (src.get("addr") or "").strip()
        pl = (src.get("place") or "").strip()
        expected = a if (not pl or pl in a) else f"{a} {pl}".strip()
        if s["address"] != expected or s["hours"] != (src.get("hours") or "").strip():
            addr_bad += 1
    rep.check("source.spots_fields_preserved", addr_bad == 0, f"주소/영업시간 불일치 {addr_bad}건")

    # 캘린더 대조
    rep.check("source.calendar_total", len(cal) == len(r2027) + len(r2026),
              f"원본 캘린더 {len(cal)} vs 내보냄 {len(r2027) + len(r2026)}")
    ck = Counter((x["title"].strip(), x["d"], x["cat"]) for x in cal)
    dk2 = Counter((r["title"], r["release_date"], r["category"]) for r in r2027 + r2026)
    rep.check("source.calendar_key_match", ck == dk2, "원본↔데이터셋 (제목, 날짜, 카테고리) 불일치")
    cal_src = Counter((x.get("src") or None) for x in cal)
    ds_src = Counter(r["source_url"] for r in r2027 + r2026)
    rep.check("source.calendar_src_match", cal_src == ds_src, "원본↔데이터셋 공식 출처 URL 불일치")


# --------------------------------------------------------------------------- #
def main() -> int:
    ap = argparse.ArgumentParser(description="KIDULT DROP 공개 데이터셋 검증기")
    ap.add_argument("--source", default=None,
                    help="원본 work/brickdrop/data 경로(있으면 교차 대조)")
    ap.add_argument("--report-json", default=str(REPO_ROOT / "validation_report.json"))
    ap.add_argument("--report-txt", default=str(REPO_ROOT / "validation_report.txt"))
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    rep = Report()

    # 파일·인코딩
    required = [
        "gacha-spots-kr.csv", "gacha-spots-kr.json",
        "releases-2027.csv", "releases-2027.json",
        "releases-2026-12.csv", "releases-2026-12.json",
    ]
    rep.check("files.required", all((DATA_DIR / f).is_file() and (DATA_DIR / f).stat().st_size > 0 for f in required),
              "필수 데이터 파일 누락")
    if rep.errors:
        emit(rep, args)
        return 1
    rep.check("files.no_bom", not any(has_bom(DATA_DIR / f) for f in required), "UTF-8 BOM 포함 파일 존재")

    spots, _ = validate_spots(rep)
    r2027, r2026 = validate_releases(rep)
    rep.check("releases.total_count", len(r2027) + len(r2026) == EXPECTED_COUNTS["releases_total"],
              f"2026-12({len(r2026)}) + 2027({len(r2027)}) != {EXPECTED_COUNTS['releases_total']}")
    # 두 릴리스 파일 사이 교차 중복 없음
    inter = set((r["title"], r["release_date"], r["category"]) for r in r2027) & \
            set((r["title"], r["release_date"], r["category"]) for r in r2026)
    rep.check("releases.cross_file_duplicates", not inter, f"파일 간 중복 {len(inter)}건")

    scan_text_safety(rep)
    validate_docs(rep)

    if args.source:
        cross_check_source(rep, Path(args.source), spots, r2027, r2026)

    emit(rep, args, spots, r2027, r2026)
    return 0 if rep.failed == 0 else 1


def emit(rep: Report, args, spots=None, r2027=None, r2026=None) -> None:
    summary = {
        "errors": rep.failed,
        "warnings": len(rep.warnings),
        "checks_passed": rep.passed,
        "checks_total": len(rep.checks),
    }
    stats = {}
    if spots is not None:
        stats = {
            "spots": len(spots),
            "regions": len({s["region"] for s in spots}),
            "zones": len({(s["region"], s["zone"]) for s in spots}),
            "releases_2027": len(r2027),
            "releases_2026_12": len(r2026),
            "releases_total": len(r2027) + len(r2026),
        }
    report = {
        "generated_at": "2026-12-27",
        "dataset": "KIDULT DROP Open Data (github-open-data-2026-12-27)",
        "summary": summary,
        "stats": stats,
        "errors": rep.errors,
        "warnings": rep.warnings,
        "checks": rep.checks,
    }
    try:
        Path(args.report_json).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except OSError as e:
        print(f"WARN: JSON 리포트 저장 실패: {e}", file=sys.stderr)

    lines = []
    lines.append("KIDULT DROP Open Data — 검증 리포트 (2026-12-27)")
    lines.append("=" * 60)
    for k, v in stats.items():
        lines.append(f"{k:20s}: {v}")
    lines.append("-" * 60)
    for c in rep.checks:
        lines.append(f"[{'PASS' if c['ok'] else 'FAIL'}] {c['id']}" + (f" — {c['detail']}" if c["detail"] and not c["ok"] else ""))
    lines.append("-" * 60)
    for w in rep.warnings:
        lines.append(f"[WARN] {w}")
    lines.append(f"RESULT: {rep.failed} errors, {len(rep.warnings)} warnings "
                 f"({rep.passed}/{len(rep.checks)} checks passed)")
    text = "\n".join(lines) + "\n"
    try:
        Path(args.report_txt).write_text(text, encoding="utf-8")
    except OSError as e:
        print(f"WARN: TXT 리포트 저장 실패: {e}", file=sys.stderr)

    if not args.quiet:
        print("\n".join(lines[-8:]))
        if rep.failed:
            print("\nERRORS:")
            for e in rep.errors:
                print("  -", e)
    else:
        print(f"RESULT: {rep.failed} errors, {len(rep.warnings)} warnings ({rep.passed}/{len(rep.checks)} checks passed)")


if __name__ == "__main__":
    raise SystemExit(main())
