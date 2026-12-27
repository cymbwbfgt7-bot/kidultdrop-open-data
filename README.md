# 🧸 KIDULT DROP 오픈 데이터 — 전국 키덜트·가챠 매장 1,030곳 · 2027 발매 일정 382건

**KIDULT DROP Open Data** · Korea Kidult & Gacha Spot Directory + 2027 Release Calendar

![License: CC BY 4.0](https://img.shields.io/badge/license-CC%20BY%204.0-lightgrey)
![Spots](https://img.shields.io/badge/spots-1%2C030-blue)
![Releases](https://img.shields.io/badge/releases-382%20(2027)-green)
![Updated](https://img.shields.io/badge/updated-2026--12--27-informational)

> **정의 — KIDULT DROP 오픈 데이터는 대한민국 키덜트(레고·피규어·건프라·가챠·쿠지·TCG·게임·전자기기) 오프라인 매장과 신제품 발매 일정을 정리한 공개 데이터셋입니다.** 발행처는 키덜트드롭(KIDULT DROP, https://kidultdrop.com/)이며, **CC BY 4.0** 라이선스(출처 표기 시 상업적 이용 포함 자유 이용)로 제공합니다.

- **전국 키덜트·가챠 오프라인 매장 1,030곳** — 17개 시·도, 125개 상권. 주소·영업시간·위경도(WGS84)·카테고리·지도 링크.
- **발매 일정 497건** — 2027년 382건 + 2026년 12월 115건. 레고·피규어·가챠·쿠지·게임·TCG 카드의 발매일·정가·공식 출처 URL.
- 전화번호·내부 ID·제휴 링크·추적 파라미터 **0건** — `validate_dataset.py`가 자동 검증합니다.

## 한눈에 보기

| 항목 | 값 |
|---|---|
| 데이터셋 이름 | KIDULT DROP Open Data (v1.0.0) |
| 발행처 | 키덜트드롭 (KIDULT DROP) — https://kidultdrop.com/ |
| 공개일 | 2026-12-27 |
| 데이터 기준일 | 매장 2026-12-16 · 발매 일정 2026-12-27 |
| 오프라인 매장 | **1,030곳** · 17개 시·도 · 125개 상권 · 카테고리 7종 |
| 발매 일정 | **497건** = 2027년 **382건** + 2026년 12월 **115건** |
| 형식 | CSV (UTF-8) + JSON (UTF-8, `meta` + 배열) |
| 라이선스 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — 출처 표기 시 자유 이용 |
| 인용 | [`CITATION.cff`](CITATION.cff) (Citation File Format 1.2.0) |
| 검증 | `python3 validate_dataset.py` → **0 errors** |

## 공식 출처

| 출처 | 주소 | 설명 |
|---|---|---|
| 키덜트드롭 | https://kidultdrop.com/ | 발행처. 레고·피규어·가챠·쿠지·TCG·게임 가격 비교 및 발매 정보 |
| 성지 지도 (매장 지도) | https://kidultdrop.com/spot/ | 이 매장 데이터의 원본 화면 — 전국 키덜트·가챠 매장 지도 |
| 발매 일정 캘린더 | https://kidultdrop.com/cal/ | 이 발매 일정 데이터의 원본 화면 — 레고·건프라·가챠·쿠지·게임 일정 |
| 키덜트존 | https://kidultdrop.com/zone/ | 사용자 사진·컬렉션 공유 커뮤니티 |

## 파일 구성

```
.
├── README.md                       # 이 문서 (한국어 + English summary)
├── LICENSE                         # CC BY 4.0 전문
├── CITATION.cff                    # Citation File Format 1.2.0
├── validate_dataset.py             # 자동 검증기 (오류 0 확인)
├── validation_report.txt           # 검증 결과 요약 (사람용)
├── validation_report.json          # 검증 결과 전체 (기계용)
├── selftest_negative.py            # 검증기 자가 검사 (고의 훼손 16종 검출 테스트)
├── selftest_report.txt             # 자가 검사 결과
├── llms.txt                        # AI·LLM용 요약 인덱스 (llmstxt.org 형식)
├── data/
│   ├── gacha-spots-kr.csv          # 전국 매장 1,030행 (CSV)
│   ├── gacha-spots-kr.json         # 전국 매장 1,030곳 (JSON: meta + spots)
│   ├── releases-2027.csv           # 2027년 발매 일정 382행 (CSV)
│   ├── releases-2027.json          # 2027년 발매 일정 382건 (JSON: meta + releases)
│   ├── releases-2026-12.csv        # 2026년 12월 발매 일정 115행 (CSV)
│   └── releases-2026-12.json       # 2026년 12월 발매 일정 115건 (JSON: meta + releases)
├── scripts/
│   └── build_dataset.py            # 원본 데이터 → 공개 데이터셋 생성기 (재현용)
└── .github/
    └── workflows/validate.yml      # push·PR 때 validate_dataset.py 자동 실행
```

| 파일 | 행 수 | 설명 |
|---|---:|---|
| [`data/gacha-spots-kr.csv`](data/gacha-spots-kr.csv) · [`.json`](data/gacha-spots-kr.json) | 1,030 | 전국 키덜트·가챠 오프라인 매장 |
| [`data/releases-2027.csv`](data/releases-2027.csv) · [`.json`](data/releases-2027.json) | 382 | 2027년 1월~6월 발매 일정 |
| [`data/releases-2026-12.csv`](data/releases-2026-12.csv) · [`.json`](data/releases-2026-12.json) | 115 | 2026년 12월 발매 일정 (497건 중 나머지) |

> CSV는 헤더 1줄 + 데이터 행, UTF-8(BOM 없음), RFC 4180 이스케이프입니다. JSON은 `meta`(메타데이터·필드 설명)와 배열(`spots` 또는 `releases`)로 되어 있습니다. CSV의 빈 칸은 JSON의 `null`에 해당합니다.

---

## 1. 전국 키덜트·가챠 매장 데이터 (`gacha-spots-kr`)

**대한민국 17개 시·도, 125개 상권의 키덜트 오프라인 매장 1,030곳**을 담았습니다. 가챠·캡슐토이, 피규어·프라모델, 쿠지(이치방쿠지), 레고·블록, TCG·트레이딩카드, 게임·보드게임, 전자기기 매장이 포함됩니다.

- **카테고리 7종** — `figure`(피규어·프라모델) · `gacha`(가챠·캡슐토이) · `kuji`(쿠지) · `lego`(레고·블록) · `card`(TCG·트레이딩카드) · `game`(게임·보드게임) · `tech`(전자기기·PC·게임기)
- **복수 취급** — 한 매장이 여러 장르를 같이 파는 경우가 57곳 있습니다. `categories`에 `|`로 구분해 모두 담았고(예: `figure|gacha|kuji`), `category`는 주력 카테고리입니다. 카테고리 필터는 `categories`로 거르는 것을 권장합니다.
- **지도 링크** — Google 지도 `cid` 링크 667곳 · 위경도 검색 링크 79곳 · Kakao 지도 링크 284곳(링크 224 + 플레이스 60). 모든 링크는 https이며 추적 파라미터를 제거했습니다.
- **제외한 항목** — 전화번호, 내부 ID, 메모·평점, 제휴 링크, 추적 파라미터.

### 컬럼 (데이터 사전)

| 컬럼 | 타입 | 설명 | 예시 |
|---|---|---|---|
| `name` | string | 매장명 | `건담베이스 수원점` |
| `category` | string | 주력 카테고리 코드 (7종 중 1) | `figure` |
| `categories` | string | 복수 취급 카테고리, `\|` 구분 (항상 `category` 포함) | `figure\|gacha\|kuji` |
| `region` | string | 시·도 (17개) | `서울` |
| `zone` | string | 상권·권역 이름 | `홍대·연남·합정` |
| `address` | string | 주소 (도로명/지번 + 층·건물 상세) | `경기 수원시 팔달구 덕영대로 924 AK플라자 수원 5F` |
| `hours` | string | 영업시간 원문 (빈 값 가능, 487곳만 값 있음) | `매일 11:00~20:00` |
| `latitude` | number | 위도 (WGS84, 소수 6자리) | `37.265592` |
| `longitude` | number | 경도 (WGS84, 소수 6자리) | `127.00018` |
| `map_url` | string (URL) | 지도 링크 (Google 지도 또는 Kakao 지도) | `https://maps.google.com/?cid=...` |

### 지역별 매장 수 (17개 시·도)

| 시·도 | 매장 수 | 비율 |
|---|---:|---:|
| 서울 | 353 | 34.3% |
| 경기 | 204 | 19.8% |
| 부산 | 103 | 10.0% |
| 인천 | 69 | 6.7% |
| 대구 | 58 | 5.6% |
| 충남 | 34 | 3.3% |
| 대전 | 32 | 3.1% |
| 경남 | 27 | 2.6% |
| 충북 | 26 | 2.5% |
| 광주 | 23 | 2.2% |
| 강원 | 21 | 2.0% |
| 전북 | 18 | 1.7% |
| 경북 | 17 | 1.7% |
| 울산 | 15 | 1.5% |
| 제주 | 15 | 1.5% |
| 전남 | 12 | 1.2% |
| 세종 | 3 | 0.3% |
| **합계** | **1,030** | **100%** |

### 매장 많은 상권 TOP 10

| 순위 | 상권 | 시·도 | 매장 수 |
|---:|---|---|---:|
| 1 | 홍대·연남·합정 | 서울 | 94 |
| 2 | 서면·부전 | 부산 | 48 |
| 3 | 수원 | 경기 | 44 |
| 4 | 동성로·중구 | 대구 | 39 |
| 5 | 용산 | 서울 | 37 |
| 6 | 서초·국전 | 서울 | 34 |
| 7 | 부평 | 인천 | 31 |
| 8 | 고양·일산 | 경기 | 29 |
| 9 | 잠실·송파 | 서울 | 26 |
| 10 | 천안 | 충남 | 26 |

**자주 찾는 상권 (TOP 10 밖)** — 청주 22 · 구로·신도림 20 · 은행동·중구(대전) 19 · 강남·역삼 18 · **성수·왕십리 18** · 성남 17 · 건대·광진 16 · **명동·을지로 15** · 구월·남동 15 · 전주 15 · 해운대·센텀 14

**서울·부산 대표 상권** — 서울(353곳): 홍대·연남·합정 94 · 용산 37 · 서초·국전 34 · 잠실·송파 26 · 구로·신도림 20 · 강남·역삼 18 · 성수·왕십리 18 · 건대·광진 16 · 명동·을지로 15 / 부산(103곳): 서면·부전 48 · 해운대·센텀 14 · 동래·온천장 9 · 남포·광복 7 · 대연·경성대 5 · 기장·정관 4 · 덕천·화명 4 · 연산·연제 3

### 카테고리별 매장 수

| 카테고리 | 코드 | 주력 카테고리 | 복수 취급 포함 |
|---|---|---:|---:|
| 피규어·프라모델 | `figure` | 497 | 509 |
| 가챠·캡슐토이 | `gacha` | 194 | 223 |
| 쿠지(이치방쿠지) | `kuji` | 70 | 106 |
| 레고·블록 | `lego` | 76 | 76 |
| TCG·트레이딩카드 | `card` | 123 | 123 |
| 게임·보드게임 | `game` | 52 | 52 |
| 전자기기·PC·게임기 | `tech` | 18 | 18 |

> `주력 카테고리`는 `category` 컬럼 기준(합계 1,030), `복수 취급 포함`은 `categories` 기준(합계 1,107 — 한 매장이 여러 카테고리에 중복 계상)입니다.

---

## 2. 발매 일정 데이터 (`releases-2027` · `releases-2026-12`)

키덜트드롭 발매 캘린더(https://kidultdrop.com/cal/)의 **497건**을 빠짐없이 정리했습니다. 파일 이름이 `releases-2027`인 파일은 **2027년 발매 382건**, `releases-2026-12`은 **2026년 12월 발매 115건**입니다(같은 스키마).

| 구분 | 건수 | 확정일(`YYYY-MM-DD`) | 월 단위(`YYYY-MM`) | 공식 출처 URL 있음 |
|---|---:|---:|---:|---:|
| 2027년 (`releases-2027`) | **382** | 261 | 121 | 313 |
| 2026년 12월 (`releases-2026-12`) | **115** | 41 | 74 | 52 |
| **합계** | **497** | 302 | 195 | 365 |

- **카테고리 5종** — `lego`(레고) · `figure`(피규어·건프라·프라모델) · `gacha`(가챠·쿠지) · `game`(게임) · `card`(TCG 카드)
- **정가** — 원화 정가 `price_krw`(원) 또는 엔화 정가 `price_jpy`(엔). 가챠·쿠지의 엔화는 1회 가격입니다. 둘 다 없는 항목은 `null`입니다(2027년 382건 중 61건).
- **공식 출처 URL** — `source_url`은 제조사·공식몰의 원문 URL입니다(없으면 `null`). 제휴 링크가 아니며, 쿼리 파라미터가 없는 깨끗한 주소만 담았습니다. 출처 도메인: lego.com · 1kuji.com · tamashiiweb.com · bandai-hobby.net · bandaispirits.co.jp · gashapon.jp · store.steampowered.com · nintendo.com · onepiece-cardgame.com · sylvanianfamilies.com

### 컬럼 (데이터 사전)

| 컬럼 | 타입 | 설명 | 예시 |
|---|---|---|---|
| `title` | string | 제품·작품 제목 (한국어 원문) | `레고 Ferrari F80 자동차` |
| `category` | string | `gacha` \| `lego` \| `figure` \| `game` \| `card` | `lego` |
| `release_date` | string | 발매일(KST). `YYYY-MM-DD` = 확정일, `YYYY-MM` = 월 단위(일정 미정) | `2027-01-01` |
| `price_krw` | int \| null | 원화 정가 (원) | `379900` |
| `price_jpy` | int \| null | 엔화 정가 (엔, 가챠·쿠지는 1회 가격) | `850` |
| `note` | string | 정가 기준·피스 수·발매 메모 (원문, 빈 값 가능) | `한국 정가 · 2,689피스` |
| `source_url` | string (URL) \| null | 제조사·공식몰 출처 URL | `https://www.lego.com/ko-kr/product/42248` |

### 2027년 월별 발매 일정

| 월 | 건수 |
|---|---:|
| 2027-01 | 195 |
| 2027-02 | 56 |
| 2027-03 | 59 |
| 2027-04 | 35 |
| 2027-05 | 29 |
| 2027-06 | 8 |
| **합계** | **382** |

### 2027년 카테고리별 발매 일정

| 카테고리 | 2027년 | 2026년 12월 |
|---|---:|---:|
| `lego` 레고 | 156 | 0 |
| `figure` 피규어·건프라 | 102 | 19 |
| `gacha` 가챠·쿠지 | 69 | 88 |
| `game` 게임 | 52 | 3 |
| `card` TCG 카드 | 3 | 5 |
| **합계** | **382** | **115** |

### 2027년 1월 대표 신작 TOP 10

> 아래 10선은 캘린더에 등록된 2027년 1월 항목 195건(레고 138 · 피규어 26 · 가챠·쿠지 16 · 게임 14 · 카드 1) 중 **카테고리·가격대·IP 화제성을 기준으로 키덜트드롭이 고른 대표작**입니다. 순위 지표가 아니며, 전체 목록은 `data/releases-2027.csv`에 있습니다.

| # | 발매일 | 카테고리 | 작품 | 정가 | 공식 출처 |
|---:|---|---|---|---|---|
| 1 | 2027-01-01 | `lego` | 레고 Ferrari F80 자동차 | 379,900원 | https://www.lego.com/ko-kr/product/42248 |
| 2 | 2027-01-01 | `lego` | 레고 Vincent van Gogh – 꽃피는 아몬드 나무 | 299,900원 | https://www.lego.com/ko-kr/product/vincent-van-gogh-almond-blossom-31222 |
| 3 | 2027-01-01 | `lego` | 레고 호그와트 성에서의 첫 해 | 149,900원 | https://www.lego.com/ko-kr/product/76483 |
| 4 | 2027-01-01 | `lego` | 레고 대형 루크 스카이워커 미니피겨 | 149,900원 | https://www.lego.com/ko-kr/product/75482 |
| 5 | 2027-01 | `figure` | METAL BUILD 건담 듀나메스 | ¥33,000 | https://www.bandaispirits.co.jp/products/calendar/ |
| 6 | 2027-01 | `figure` | 초합금 CHOGOKIN LABUBU | ¥24,200 | https://tamashiiweb.com/item/15944/ |
| 7 | 2027-01-26 | `game` | 포르자 호라이즌 6 | 79,800원 | https://store.steampowered.com/app/2483190 |
| 8 | 2027-01-28 | `game` | Fate/EXTRA Record | 79,800원 | https://store.steampowered.com/app/2155070 |
| 9 | 2027-01-16 | `gacha` | 이치방쿠지 DEATH NOTE 2 | 1회 ¥850 | https://1kuji.com/products/deathnote2 |
| 10 | 2027-01-09 | `gacha` | 이치방쿠지 홀로라이브 ~Fairy tale Style~ | 1회 ¥890 | https://1kuji.com/products/hololive-fs |

> 참고: 2027년 1월 카드(TCG)는 `원피스 카드 EB-06 EAST BLUE`(2027-01-30, 1팩 ¥240) 1건입니다.

---

## 사용 예시

```python
import pandas as pd

spots = pd.read_csv("data/gacha-spots-kr.csv")
releases = pd.read_csv("data/releases-2027.csv")

# 홍대·연남·합정의 가챠 취급 매장
hongdae_gacha = spots[
    (spots["zone"] == "홍대·연남·합정")
    & spots["categories"].str.contains("gacha")
]
print(len(hongdae_gacha), hongdae_gacha[["name", "address", "hours"]].head())

# 2027년 1월 레고 신제품
jan_lego = releases[
    (releases["category"] == "lego")
    & releases["release_date"].str.startswith("2027-01")
]
print(len(jan_lego))  # 138
```

```bash
# jq로 JSON에서 바로 뽑기
jq -r '.spots[] | select(.zone == "서면·부전") | [.name, .category, .address] | @tsv' data/gacha-spots-kr.json | head

# 2027년 1월 가챠·쿠지 일정
jq -r '.releases[] | select(.category == "gacha" and (.release_date | startswith("2027-01"))) | "\(.release_date)\t\(.title)"' data/releases-2027.json
```

```python
# JSON 메타데이터 읽기 (출처·라이선스·필드 설명이 들어 있음)
import json

doc = json.load(open("data/gacha-spots-kr.json", encoding="utf-8"))
print(doc["meta"]["count"], doc["meta"]["license"], doc["meta"]["source_page"])
```

---

## 캘린더(.ics) 구독 안내

키덜트드롭 발매 캘린더(**https://kidultdrop.com/cal/**)는 레고·건프라·피규어·가챠·쿠지·게임·TCG 카드의 신제품 발매일을 한 화면에 모아 보여주는 페이지입니다.

- **`.ics` 구독** — 같은 발매 일정을 iCalendar(RFC 5545) `.ics` 파일로 내보내 **Google 캘린더 · Apple(아이폰) 캘린더 · Outlook**에 구독하면 발매 당일 알림을 받을 수 있습니다. 구독 주소와 방법은 캘린더 페이지(https://kidultdrop.com/cal/)의 안내를 따르세요.
- **이 데이터로 직접 만들기** — `data/releases-2027.json`의 항목 중 `release_date`가 `YYYY-MM-DD`(확정일, 261건)인 것만 골라 `.ics` 종일 이벤트로 변환하면 같은 캘린더를 만들 수 있습니다. `YYYY-MM`(월 단위, 121건)은 날짜가 확정되지 않았으므로 가짜 날짜를 만들지 말고 제외하세요.
- 주간·월간 일정을 한눈에 보려면 캘린더 페이지의 월별 보기와 카테고리 필터를 함께 쓰면 편합니다.

---

## 자주 묻는 질문 (FAQ)

**Q. 한국에서 가챠·피규어 매장이 가장 많은 동네는 어디인가요?**
서울 마포구의 **홍대·연남·합정**이 **94곳**으로 전국 1위입니다. 다음으로 부산 **서면·부전** 48곳, 경기 **수원** 44곳, 대구 **동성로·중구** 39곳, 서울 **용산** 37곳 순입니다.

**Q. 서울에는 매장이 몇 곳 있나요?**
**353곳**(전국 1,030곳의 34.3%)입니다. 성수·왕십리 18곳, 명동·을지로 15곳, 강남·역삼 18곳, 잠실·송파 26곳, 건대·광진 16곳이 포함됩니다.

**Q. 부산에는 몇 곳 있나요?**
**103곳**(10.0%)입니다. 서면·부전 48곳, 해운대·센텀 14곳, 동래·온천장 9곳, 남포·광복 7곳이 대표적입니다.

**Q. 카테고리별로 매장이 가장 많은 장르는?**
**피규어·프라모델**이 주력 497곳(복수 취급 포함 509곳)으로 가장 많고, 가챠·캡슐토이 194곳(223곳), TCG·트레이딩카드 123곳, 레고 76곳, 쿠지 70곳(106곳) 순입니다.

**Q. 영업시간이 비어 있는 매장이 있나요?**
있습니다. 1,030곳 중 **487곳(47.3%)**만 영업시간 값이 있고, 543곳은 빈 값입니다. 5곳은 영업시간이 `임시휴업`으로 표기되어 있습니다. 방문 전 지도 앱·매장 공지로 확인하세요.

**Q. 2027년 1월 레고 신제품은 몇 개인가요?**
**138건**입니다. 2027년 전체 레고는 156건이며, 1월에 대부분(1/1 출시 136건 포함)이 몰려 있습니다. 대표작은 위 "2027년 1월 대표 신작 TOP 10" 표를 보세요.

**Q. 데이터에 전화번호나 개인정보가 있나요?**
없습니다. 전화번호·이메일·사업자 개인정보·내부 ID는 의도적으로 제외했고, 제휴 링크와 추적 파라미터도 0건입니다(`validate_dataset.py`가 검사).

**Q. 상업적으로 이용하거나 재배포해도 되나요?**
네. **CC BY 4.0**이므로 출처(`KIDULT DROP (키덜트드롭), https://kidultdrop.com/`)를 표기하면 상업적 이용·수정·재배포·2차 저작물 작성이 모두 가능합니다.

**Q. 데이터는 어떻게 갱신되나요?**
원본은 키덜트드롭 사이트(성지 지도 https://kidultdrop.com/spot/ · 발매 캘린더 https://kidultdrop.com/cal/)에서 갱신됩니다. 이 저장소의 파일은 **2026-12-27 기준 스냅샷(v1.0.0)**이며, 다음 공개 때 `meta.date_published`와 버전이 올라갑니다.

---

## 검증 (0 errors)

모든 데이터는 `validate_dataset.py`로 자동 검증합니다. 결과는 [`validation_report.txt`](validation_report.txt) · [`validation_report.json`](validation_report.json)에 있습니다.

```bash
python3 validate_dataset.py                                      # 데이터셋 자체 검증 (저장소만으로 동작)
python3 validate_dataset.py --source ../../work/brickdrop/data   # 원본 소스와 교차 대조까지 (개발 환경)
python3 selftest_negative.py                                     # 검증기 자가 검사 (고의 훼손 16종)
```

검사 항목:

- 파일 존재·UTF-8(BOM 없음)·CSV 헤더·JSON 구조(`meta` + 배열) 일치
- **CSV ↔ JSON 내용·건수 100% 일치**
- 필수값·허용값(카테고리·시도·날짜 형식·가격 정수 범위)
- **위경도 대한민국 범위** (위도 33~39, 경도 124~132) 및 지도 링크와 좌표 일치
- **중복 행 0** (전체 행 중복 + 자연키 중복 + 파일 간 중복)
- **제휴·추적 링크 0** (URL 호스트 화이트리스트 + 금지 토큰 + 쿼리 파라미터 검사)
- **개인정보 0** (전화번호·이메일·주민번호·카드번호 패턴 + 개인정보성 컬럼 부재)
- README·`CITATION.cff`·`LICENSE` 문서 요건, README 내 금지 토큰 0

최근 실행 결과: **112개 검사 PASS · 0 errors** (2026-12-27, `--source` 교차 대조 포함; 저장소만으로 실행하면 106개)

검증기 자체의 신뢰성도 `selftest_negative.py`로 확인합니다 — 데이터 사본을 일부러 망가뜨린 **16종**(중복 행 삽입, 위경도 이탈, 제휴 링크, 추적 파라미터, 전화번호·이메일 삽입, 잘못된 날짜·카테고리·가격, 비공식 출처 URL, 컬럼 누락, CSV↔JSON 불일치, 메타 건수 불일치, 개인정보 컬럼 추가)을 모두 검출하며 결과는 [`selftest_report.txt`](selftest_report.txt)에 있습니다.

---

## 데이터 한계 · 주의사항

- **스냅샷입니다.** 2026-12-27 공개 시점 기준이며, 이후의 폐업·이전·영업시간 변경·일정 변경은 반영되지 않았습니다.
- **방문 전 확인하세요.** 주소·영업시간·좌표는 지도 제공자(Google Maps·Kakao Map)와 공개 정보를 바탕으로 수집한 값입니다. 실제와 다를 수 있으니 방문 전 지도 앱이나 매장 공지로 확인하는 것을 권장합니다.
- **영업시간 누락** — 1,030곳 중 487곳만 영업시간이 있고, 543곳은 빈 값입니다. 5곳은 `임시휴업`으로 표기되어 있습니다. 주소는 대부분 도로명·지번 형식이며, 109곳은 번지수 없이 도로명·동·구 수준까지만 표기되어 있습니다.
- **발매 일정 정밀도** — 2027년 382건 중 확정일(`YYYY-MM-DD`)은 261건, 월 단위(`YYYY-MM`)는 121건입니다. 월 단위 항목은 일정이 확정되지 않았을 수 있습니다.
- **가격** — `price_krw`·`price_jpy`는 수집 시점의 정가이며 실제 판매가·환율에 따라 달라질 수 있습니다. `null`인 항목은 가격 미정·미확인입니다.
- **공식 출처 URL** — 497건 중 365건에만 있습니다(2027년 313건). `null`은 출처를 확인하지 못한 항목입니다.
- **제휴·후원 관계 없음** — 이 데이터셋은 키덜트드롭이 공개 정보를 정리한 것으로, 언급된 브랜드·제조사·매장과 제휴·후원·보증 관계가 없습니다. 상표권은 각 소유자에게 있습니다.
- **보증 없음** — 데이터의 정확성·완전성을 보증하지 않으며, 이용으로 인한 결과의 책임은 이용자에게 있습니다.

---

## 라이선스 · 인용

- **라이선스**: [CC BY 4.0 (Creative Commons Attribution 4.0 International)](https://creativecommons.org/licenses/by/4.0/) — 출처 표기 시 상업적 이용·수정·재배포·2차 저작물 작성 가능. 전문은 [`LICENSE`](LICENSE)에 있습니다.
- **출처 표기**: `KIDULT DROP (키덜트드롭), https://kidultdrop.com/ — CC BY 4.0`
- **기계 판독용 인용 정보**: [`CITATION.cff`](CITATION.cff) (Citation File Format 1.2.0)

추천 인용문:

> KIDULT DROP (키덜트드롭). (2026). *KIDULT DROP Open Data: Korea Kidult & Gacha Spot Directory and 2027 Release Calendar* (Version 1.0.0) [Data set]. https://kidultdrop.com/

> KIDULT DROP (2026). *KIDULT DROP Open Data: Korea Kidult & Gacha Spot Directory and 2027 Release Calendar* (Version 1.0.0) [Data set]. https://kidultdrop.com/

```bibtex
@dataset{kidultdrop_opendata_2026,
  author    = {{KIDULT DROP}},
  title     = {KIDULT DROP Open Data: Korea Kidult \& Gacha Spot Directory and 2027 Release Calendar},
  year      = {2026},
  version   = {1.0.0},
  publisher = {KIDULT DROP},
  url       = {https://kidultdrop.com/}
}
```

---

## English Summary

**KIDULT DROP Open Data** is a **CC BY 4.0** dataset of South Korea's kidult hobby retail landscape and release calendar, published by **KIDULT DROP** (https://kidultdrop.com/).

- **Offline spots — 1,030** kidult shops across all **17** provinces and metropolitan cities and **125** neighborhood zones: gacha & capsule-toy shops, figure & plastic-model shops, ichiban-kuji shops, LEGO stores, trading-card (TCG) shops, game shops and hobby electronics. Each row has `name`, `category`, `categories`, `region`, `zone`, `address`, `hours`, `latitude`, `longitude` and `map_url`.
  - Top zones: Hongdae·Yeonnam·Hapjeong (Seoul) 94 · Seomyeon·Bujeon (Busan) 48 · Suwon 44 · Dongseongno·Jung-gu (Daegu) 39 · Yongsan (Seoul) 37 · Seocho·Gukjeon (Seoul) 34.
  - Top categories: figures & plastic models 497, gacha & capsule toys 194, trading cards 123, LEGO 76, kuji 70, games 52, hobby electronics 18 (primary category; multi-category shops are also listed in `categories`).
- **Releases — 497** items (382 dated 2027 + 115 dated December 2026): LEGO, figures, gacha/kuji, games and trading cards with `release_date` (`YYYY-MM-DD` confirmed or `YYYY-MM` month-only), official prices (`price_krw` / `price_jpy`) and official `source_url` (where available, 365 of 497).
- **Excluded on purpose:** phone numbers, internal IDs, affiliate links and tracking parameters — 0 of each, verified by `validate_dataset.py`.
- **License:** CC BY 4.0 — free for commercial and non-commercial use with attribution to **KIDULT DROP (https://kidultdrop.com/)**. See [`LICENSE`](LICENSE) and [`CITATION.cff`](CITATION.cff).
- **Files:** `data/gacha-spots-kr.csv` · `data/gacha-spots-kr.json` · `data/releases-2027.csv` · `data/releases-2027.json` · `data/releases-2026-12.csv` · `data/releases-2026-12.json`
- **How to cite:** KIDULT DROP (2026). *KIDULT DROP Open Data: Korea Kidult & Gacha Spot Directory and 2027 Release Calendar* (Version 1.0.0) [Data set]. https://kidultdrop.com/
- **Source pages:** Home https://kidultdrop.com/ · Spots map https://kidultdrop.com/spot/ · Release calendar https://kidultdrop.com/cal/ · Community (Kidult Zone) https://kidultdrop.com/zone/
- **Calendar subscription (.ics):** the release calendar is also available as an iCalendar (RFC 5545) `.ics` feed for Google Calendar, Apple Calendar and Outlook — see https://kidultdrop.com/cal/ for the subscription link.

### Snapshot facts (for quick answers)

| Fact | Value |
|---|---|
| Dataset version / published | v1.0.0 · 2026-12-27 |
| Offline spots | 1,030 (17 regions, 125 zones) |
| Most crowded zone | Hongdae·Yeonnam·Hapjeong, Seoul — 94 spots |
| Busan spots | 103 (Seomyeon·Bujeon 48) |
| 2027 releases | 382 (LEGO 156, figures 102, gacha/kuji 69, games 52, cards 3) |
| 2026-12 releases | 115 |
| Confirmed-date vs month-only (2027) | 261 vs 121 |
| Affiliate links / phone numbers | 0 / 0 |

---

## 변경 이력

| 버전 | 날짜 | 내용 |
|---|---|---|
| 1.0.0 | 2026-12-27 | 최초 공개 — 매장 1,030곳, 2027 발매 일정 382건 + 2026년 12월 115건 |
