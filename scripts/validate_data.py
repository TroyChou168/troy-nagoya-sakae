#!/usr/bin/env python3
"""Validate the committed Sakae guide data before deployment.

The minimum counts are deliberate review gates, not estimates. Lowering one should require
an explicit, reviewed data change so a broken scraper cannot silently publish a smaller guide.
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

MIN_TOTAL_RECORDS = 1591
MINIMUM_FACILITY_COUNTS = {
    "central-park": 89,
    "oasis21": 31,
    "mori-chikagai": 86,
    "sakaechika": 67,
    "sunshine-sakae": 12,
    "maruei-galleria": 28,
    "skyle-nova-melsa": 72,
    "haera": 65,
    "mitsukoshi": 339,
    "lachic": 127,
    "chunichi-building": 80,
    "matsuzakaya": 186,
    "zero-gate": 8,
    "parco": 306,
    "apple-sakae": 1,
    "donki-sakae-3chome": 1,
    "donki-sakae": 1,
    "rayard-hisaya": 37,
    "bino-sakae": 20,
    "blossa": 18,
    "nadya-park": 17,
}

REMOVE_CHARS = set("・･·'’‘`\"“”&＆+＋/／\\()（）[]【】{}<>〈〉《》,，.。:：;；!！?？-_")
STORE_FIELDS = {
    "id", "facility", "floor", "zone", "name_ja", "name_en", "name_zh",
    "aliases", "category", "source_url", "verified",
}


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def norm(value="") -> str:
    text = unicodedata.normalize("NFKC", str(value or "")).casefold()
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    text = "".join(ch for ch in text if not ch.isspace() and ch not in REMOVE_CHARS)
    return "".join(chr(ord(ch) - 0x60) if "ァ" <= ch <= "ヶ" else ch for ch in text)


class QuickSearchParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.queries: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag != "button":
            return
        query = dict(attrs).get("data-q")
        if query:
            self.queries.append(query)


def quick_searches() -> list[str]:
    parser = QuickSearchParser()
    parser.feed((ROOT / "index.html").read_text(encoding="utf-8"))
    # Keep this regression case even if somebody accidentally removes its homepage button.
    return list(dict.fromkeys([*parser.queries, "寶可夢"]))


def search_matches(store: dict, query: str, facilities: dict[str, dict]) -> bool:
    facility = facilities.get(store.get("facility"), {})
    values = [
        store.get("name_zh"), store.get("name_en"), store.get("name_ja"),
        *(store.get("aliases") or []), store.get("category"), store.get("floor"),
        store.get("zone"), facility.get("name_zh"), facility.get("name_en"),
        facility.get("name_ja"), facility.get("exit"),
    ]
    needle = norm(query)
    return bool(needle) and needle in norm(" | ".join(str(v) for v in values if v))


def status_number(status: dict, preferred: str, legacy: tuple[str, ...], warnings: list[str]):
    if preferred in status:
        return status[preferred]
    for key in legacy:
        if key in status:
            warnings.append(f"update_status.json 使用舊欄位 {key!r}；下次更新會寫成 {preferred!r}")
            return status[key]
    return None


def validate() -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    stores = load_json(DATA / "stores.json")
    seed = load_json(DATA / "stores.seed.json")
    facility_rows = load_json(DATA / "facilities.json")
    status = load_json(DATA / "update_status.json")

    if stores != seed:
        errors.append("stores.json 與 stores.seed.json 不一致")

    facility_ids = [row.get("id") for row in facility_rows]
    duplicate_facilities = sorted(k for k, count in Counter(facility_ids).items() if k and count > 1)
    if duplicate_facilities:
        errors.append(f"facilities.json 有重複 ID：{duplicate_facilities}")
    facilities = {row["id"]: row for row in facility_rows if row.get("id")}

    missing_fields = []
    bad_aliases = []
    for index, store in enumerate(stores):
        missing = sorted(STORE_FIELDS.difference(store))
        if missing:
            missing_fields.append((index, missing))
        if not isinstance(store.get("aliases"), list):
            bad_aliases.append(index)
    if missing_fields:
        errors.append(f"店家缺必要欄位（前 10 筆）：{missing_fields[:10]}")
    if bad_aliases:
        errors.append(f"aliases 不是陣列（前 10 筆索引）：{bad_aliases[:10]}")

    ids = [store.get("id") for store in stores]
    missing_ids = [index for index, store_id in enumerate(ids) if not store_id]
    duplicate_ids = sorted(k for k, count in Counter(ids).items() if k and count > 1)
    if missing_ids:
        errors.append(f"店家缺 ID（前 10 筆索引）：{missing_ids[:10]}")
    if duplicate_ids:
        errors.append(f"店家 ID 重複：{duplicate_ids[:20]}")

    unknown_facilities = sorted({store.get("facility") for store in stores}.difference(facilities))
    if unknown_facilities:
        errors.append(f"店家引用不存在的 facility：{unknown_facilities}")

    actual_counts = Counter(store.get("facility") for store in stores)
    if len(stores) < MIN_TOTAL_RECORDS:
        errors.append(f"總筆數高風險縮水：{len(stores)} < 最低門檻 {MIN_TOTAL_RECORDS}")
    for facility, minimum in MINIMUM_FACILITY_COUNTS.items():
        actual = actual_counts.get(facility, 0)
        if actual < minimum:
            errors.append(f"{facility} 高風險縮水：{actual} < 最低門檻 {minimum}")

    status_total = status_number(status, "total_records", ("output_total", "count"), warnings)
    status_facilities = status_number(status, "facility_count", ("facility_total",), warnings)
    if status_total is None:
        errors.append("update_status.json 缺少 total_records")
    elif status_total != len(stores):
        errors.append(f"update_status 總筆數 {status_total} != stores.json {len(stores)}")
    actual_facility_count = len(actual_counts)
    if status_facilities is None:
        errors.append("update_status.json 缺少 facility_count")
    elif status_facilities != actual_facility_count:
        errors.append(f"update_status 設施數 {status_facilities} != stores.json {actual_facility_count}")
    if isinstance(status.get("facility_counts"), dict):
        status_counts = status["facility_counts"]
        mismatches = {facility: (status_counts.get(facility), count)
                      for facility, count in actual_counts.items()
                      if status_counts.get(facility) != count}
        extra = sorted(set(status_counts).difference(actual_counts))
        if mismatches or extra:
            errors.append(f"update_status facility_counts 不一致：{mismatches}; 多餘={extra}")

    for query in quick_searches():
        if not any(search_matches(store, query, facilities) for store in stores):
            errors.append(f"快捷搜尋沒有結果：{query}")

    return errors, warnings


def main() -> int:
    try:
        errors, warnings = validate()
    except (OSError, json.JSONDecodeError) as exc:
        print(f"[FAIL] 無法讀取資料：{exc}", file=sys.stderr)
        return 1
    for warning in warnings:
        print(f"[WARN] {warning}")
    if errors:
        for error in errors:
            print(f"[FAIL] {error}", file=sys.stderr)
        return 1
    print(f"[OK] 資料驗證通過：至少 {MIN_TOTAL_RECORDS} 筆、{len(MINIMUM_FACILITY_COUNTS)} 個設施門檻、所有快捷搜尋皆有結果")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
