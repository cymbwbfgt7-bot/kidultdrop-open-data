#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""selftest_negative.py — validate_dataset.py의 자가 검증(고의 훼손 테스트)

데이터셋 사본을 임시 폴더에 복사하고 한 곳씩 일부러 망가뜨린 뒤,
`validate_dataset.py`가 해당 오류를 실제로 잡아내는지 확인한다.
모든 시나리오가 검출되면 exit 0, 하나라도 놓치면 exit 1.

사용:
    python3 selftest_negative.py
"""
from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def write_json(p: Path, doc) -> None:
    p.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def read_csv(p: Path):
    with p.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    return rows[0], rows[1:]


def write_csv(p: Path, header, rows) -> None:
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def sync_spot(work: Path, idx: int, **changes) -> None:
    """spots JSON과 CSV의 같은 행을 함께 바꾼다(CSV↔JSON 일치를 유지한 채 특정 검사만 유도)."""
    jp = work / "data/gacha-spots-kr.json"
    doc = read_json(jp)
    doc["spots"][idx].update(changes)
    write_json(jp, doc)

    cp = work / "data/gacha-spots-kr.csv"
    header, rows = read_csv(cp)
    for k, v in changes.items():
        rows[idx][header.index(k)] = "" if v is None else str(v)
    write_csv(cp, header, rows)


def sync_release(work: Path, fname: str, idx: int, **changes) -> None:
    jp = work / f"data/{fname}.json"
    doc = read_json(jp)
    doc["releases"][idx].update(changes)
    write_json(jp, doc)

    cp = work / f"data/{fname}.csv"
    header, rows = read_csv(cp)
    for k, v in changes.items():
        rows[idx][header.index(k)] = "" if v is None else str(v)
    write_csv(cp, header, rows)


# --------------------------------------------------------------------------- #
# 시나리오: (이름, 변조 함수, 기대하는 체크 id 조각)
# --------------------------------------------------------------------------- #
def case_duplicate_spot(work: Path) -> None:
    jp = work / "data/gacha-spots-kr.json"
    cp = work / "data/gacha-spots-kr.csv"
    doc = read_json(jp)
    doc["spots"].append(dict(doc["spots"][0]))
    doc["meta"]["count"] += 1
    write_json(jp, doc)
    header, rows = read_csv(cp)
    rows.append(list(rows[0]))
    write_csv(cp, header, rows)


def case_out_of_range_lat(work: Path) -> None:
    sync_spot(work, 5, latitude=10.0)


def case_affiliate_map_url(work: Path) -> None:
    sync_spot(work, 10, map_url="https://lpweb.kr/click.php?a=100711201&l=9999")


def case_phone_number(work: Path) -> None:
    sync_spot(work, 20, hours="010-1234-5678")


def case_email(work: Path) -> None:
    sync_spot(work, 21, address="서울 어딘가 owner@example.com")


def case_bad_release_date(work: Path) -> None:
    sync_release(work, "releases-2027", 0, release_date="2027-13-01")


def case_bad_category(work: Path) -> None:
    sync_release(work, "releases-2027", 1, category="food")


def case_non_official_source(work: Path) -> None:
    sync_release(work, "releases-2027", 2, source_url="https://example.com/item/1")


def case_negative_price(work: Path) -> None:
    sync_release(work, "releases-2027", 3, price_krw=-100)


def case_extra_tracking_param(work: Path) -> None:
    jp = work / "data/gacha-spots-kr.json"
    cp = work / "data/gacha-spots-kr.csv"
    doc = read_json(jp)
    idx = next(i for i, s in enumerate(doc["spots"]) if s["map_url"].startswith("https://maps.google.com/?cid="))
    new_url = doc["spots"][idx]["map_url"] + "&g_mp=track"
    doc["spots"][idx]["map_url"] = new_url
    write_json(jp, doc)
    header, rows = read_csv(cp)
    rows[idx][header.index("map_url")] = new_url
    write_csv(cp, header, rows)


def case_missing_column(work: Path) -> None:
    cp = work / "data/gacha-spots-kr.csv"
    header, rows = read_csv(cp)
    header = header[:-1]
    write_csv(cp, header, [r[:-1] for r in rows])


def case_duplicate_release(work: Path) -> None:
    jp = work / "data/releases-2027.json"
    cp = work / "data/releases-2027.csv"
    doc = read_json(jp)
    doc["releases"].append(dict(doc["releases"][0]))
    doc["meta"]["count"] += 1
    write_json(jp, doc)
    header, rows = read_csv(cp)
    rows.append(list(rows[0]))
    write_csv(cp, header, rows)


def case_remove_readme_zone_link(work: Path) -> None:
    p = work / "README.md"
    p.write_text(p.read_text(encoding="utf-8").replace("https://kidultdrop.com/zone/", "https://example.com/"), encoding="utf-8")


def case_wrong_meta_count(work: Path) -> None:
    jp = work / "data/gacha-spots-kr.json"
    doc = read_json(jp)
    doc["meta"]["count"] += 1
    write_json(jp, doc)


def case_csv_json_mismatch(work: Path) -> None:
    jp = work / "data/releases-2027.json"
    doc = read_json(jp)
    doc["releases"][0]["title"] = doc["releases"][0]["title"] + " (변조)"
    write_json(jp, doc)


def case_pii_field(work: Path) -> None:
    jp = work / "data/gacha-spots-kr.json"
    doc = read_json(jp)
    for s in doc["spots"]:
        s["tel"] = "010-0000-0000"
    write_json(jp, doc)


CASES = [
    ("duplicate_spot_row", case_duplicate_spot, "spots.duplicate"),
    ("out_of_range_lat", case_out_of_range_lat, "spots.coordinates"),
    ("affiliate_map_url", case_affiliate_map_url, "spots.map_url"),
    ("phone_number_in_hours", case_phone_number, "safety.pii_phone"),
    ("email_in_address", case_email, "safety.pii_email"),
    ("invalid_release_date", case_bad_release_date, "releases-2027.release_date"),
    ("invalid_category", case_bad_category, "releases-2027.category"),
    ("non_official_source_url", case_non_official_source, "releases-2027.source_url"),
    ("negative_price", case_negative_price, "releases-2027.price"),
    ("tracking_param_on_map_url", case_extra_tracking_param, "spots.map_url"),
    ("missing_csv_column", case_missing_column, "spots.csv_header"),
    ("duplicate_release_row", case_duplicate_release, "releases-2027.duplicate"),
    ("readme_zone_link_removed", case_remove_readme_zone_link, "docs.readme.zone"),
    ("wrong_meta_count", case_wrong_meta_count, "spots.meta.count"),
    ("csv_json_mismatch", case_csv_json_mismatch, "releases-2027.csv_json_equal"),
    ("pii_tel_field_added", case_pii_field, "spots.json_keys"),
]


def main() -> int:
    lines: list[str] = []
    ok_all = True

    # 먼저 정상 사본이 통과하는지(대조군)
    with tempfile.TemporaryDirectory() as td:
        clean = Path(td) / "clean"
        shutil.copytree(ROOT, clean)
        r = subprocess.run([sys.executable, "validate_dataset.py", "--quiet"], cwd=clean,
                           capture_output=True, text=True)
        passed_clean = (r.returncode == 0)
        lines.append(f"[{'PASS' if passed_clean else 'FAIL'}] control (정상 데이터는 0 errors) — {r.stdout.strip()}")
        ok_all = ok_all and passed_clean

    for name, mutate, expect in CASES:
        with tempfile.TemporaryDirectory() as td:
            work = Path(td) / "pkg"
            shutil.copytree(ROOT, work)
            mutate(work)
            report = Path(td) / "report.json"
            r = subprocess.run(
                [sys.executable, "validate_dataset.py", "--quiet",
                 "--report-json", str(report), "--report-txt", str(Path(td) / "report.txt")],
                cwd=work, capture_output=True, text=True,
            )
            caught = False
            errors = []
            if report.is_file():
                errors = json.loads(report.read_text(encoding="utf-8")).get("errors", [])
            if r.returncode != 0 and any(expect in e for e in errors):
                caught = True
            ok_all = ok_all and caught
            first = next((e for e in errors if expect in e), errors[0] if errors else "(오류 없음)")
            lines.append(f"[{'PASS' if caught else 'FAIL'}] {name} — 기대 '{expect}' / 검출 {len(errors)}건: {first[:140]}")

    text = "\n".join(lines)
    print(text)
    (ROOT / "selftest_report.txt").write_text(
        "KIDULT DROP Open Data — selftest_negative.py 결과\n" + "=" * 60 + "\n" + text +
        f"\n\n결과: {sum(1 for l in lines if l.startswith('[PASS]'))}/{len(lines)} 시나리오 검출\n"
        "RESULT: " + ("ALL PASS" if ok_all else "FAIL") + "\n",
        encoding="utf-8",
    )
    print("\nRESULT:", "ALL PASS" if ok_all else "FAIL")
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())
