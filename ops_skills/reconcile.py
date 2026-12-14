"""Price reconcile: a menu comp against the price export, before anything gets built.

Catches the problems that otherwise surface as a support ticket after launch:
  mismatch    the comp price and the export price differ
  missing     the item isn't in the export at all
  inactive    the item exists but is switched off
  ambiguous   one display name matches several codes and nothing settles which
  ok          one active code, price matches (or the comp gave no price)

Zero-price lines (toppings, flavors, headers) are valid and never flagged as
mismatches. Display names may arrive HTML-encoded, sometimes twice, so names
are decoded before matching.
"""
from __future__ import annotations

import csv
import html
import re
from collections import defaultdict


def clean(name: str) -> str:
    text = html.unescape(html.unescape(name or ""))
    text = re.sub(r"<[^>]+>", " ", text)
    text = text.replace("®", "").replace("™", "")
    return re.sub(r"\s+", " ", text).strip().lower()


def read_csv(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        return [{k.strip(): (v or "").strip() for k, v in row.items()} for row in csv.DictReader(fh)]


def index_export(rows: list[dict]) -> tuple[dict, dict]:
    by_code = {r["code"]: r for r in rows}
    by_name: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_name[clean(r["display_name"])].append(r)
    return by_code, by_name


def price_of(value: str) -> float | None:
    value = (value or "").replace("$", "").strip()
    return round(float(value), 2) if value else None


def resolve(item: dict, by_code: dict, by_name: dict) -> tuple[dict | None, str]:
    code = item.get("code", "")
    if code:
        row = by_code.get(code)
        return (row, "") if row else (None, f"code {code} not in export")
    candidates = by_name.get(clean(item["item"]), [])
    size = item.get("size", "").lower()
    if size:
        sized = [r for r in candidates if r.get("size", "").lower() == size]
        candidates = sized or candidates
    if not candidates:
        return None, "name not in export"
    if len(candidates) > 1:
        codes = ", ".join(sorted(r["code"] for r in candidates))
        return None, f"ambiguous: {codes}"
    return candidates[0], ""


def check(board: list[dict], export: list[dict]) -> list[dict]:
    by_code, by_name = index_export(export)
    results = []
    for item in board:
        row, why = resolve(item, by_code, by_name)
        result = {"slot": item.get("slot", ""), "item": item["item"]}
        if row is None:
            result["status"] = "ambiguous" if why.startswith("ambiguous") else "missing"
            result["detail"] = why
        elif row.get("active", "Y").upper() != "Y":
            result.update(status="inactive", code=row["code"], detail="switched off in the export")
        else:
            want, have = price_of(item.get("price", "")), price_of(row.get("price", ""))
            result["code"] = row["code"]
            if want is not None and have is not None and want != have and not (want == 0 or have == 0):
                result.update(status="mismatch", detail=f"comp {want:.2f}, export {have:.2f}")
            else:
                result["status"] = "ok"
        results.append(result)
    return results


def summary(results: list[dict]) -> dict:
    counts: dict[str, int] = defaultdict(int)
    for r in results:
        counts[r["status"]] += 1
    return {"total": len(results), **dict(sorted(counts.items())),
            "ready_to_build": all(r["status"] == "ok" for r in results)}
