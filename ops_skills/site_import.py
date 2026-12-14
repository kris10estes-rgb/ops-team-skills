"""Site import builder: an address list becomes a bulk-import file.

File only. A person reviews the file and runs the import. Sites already live
are left out, and any site missing a time zone stops the build rather than
defaulting to the wrong one.
"""
from __future__ import annotations

import csv
import io

COLUMNS = ["site_code", "site_name", "address", "city", "state", "postal_code", "country", "time_zone"]


def read_csv(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        return [{k.strip(): (v or "").strip() for k, v in row.items()} for row in csv.DictReader(fh)]


def build(sites: list[dict], live_codes: set[str], zones: dict[str, str], client: str) -> dict:
    rows, skipped_live, problems = [], [], []
    seen = set()
    for s in sites:
        code = s["store_id"]
        if code in live_codes:
            skipped_live.append(code)
            continue
        if code in seen:
            problems.append({"store_id": code, "problem": "listed twice"})
            continue
        seen.add(code)
        zone = zones.get(s.get("state", "").upper())
        if not zone:
            problems.append({"store_id": code, "problem": f"no time zone for state '{s.get('state', '')}'"})
            continue
        rows.append({
            "site_code": code,
            "site_name": f"{client} #{code}",
            "address": s["address"],
            "city": s["city"],
            "state": s["state"].upper(),
            "postal_code": s["postal_code"],
            "country": s.get("country", "US"),
            "time_zone": zone,
        })
    return {"rows": rows, "skipped_live": skipped_live, "problems": problems,
            "ready": not problems}


def to_csv(rows: list[dict]) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()
