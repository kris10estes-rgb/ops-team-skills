"""Rollout pre-check: every site in tomorrow's rollout against the lists the team already holds.

Report only. It reads, sorts each finding by the team that owns the fix, and
changes nothing. A blocking finding makes the exit code non-zero.

Owners:
  project team   approval to install, schedule
  content ops    device count against layout, menu variant, site groups
  client lead    data only the client can confirm (POS, hours, menu items)
"""
from __future__ import annotations

import csv
import json

OWNERS = ("project team", "content ops", "client lead")


def read_csv(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        return [{k.strip(): (v or "").strip() for k, v in row.items()} for row in csv.DictReader(fh)]


def is_test_row(row: dict) -> bool:
    name = row.get("store_name", "").lower()
    return any(word in name for word in ("test", "lab", "demo"))


def check_site(site: dict, master: dict | None, layouts: dict, groups: dict) -> list[dict]:
    sid = site["store_id"]
    if master is None:
        return [{"store_id": sid, "owner": "content ops", "blocking": True,
                 "finding": "Not on the store master list. Stop and confirm the store number."}]

    findings = []

    def add(owner: str, text: str, blocking: bool) -> None:
        findings.append({"store_id": sid, "owner": owner, "blocking": blocking, "finding": text})

    if master.get("approved_to_install", "").lower() != "yes":
        add("project team", "Not approved to install.", True)

    expected = layouts.get(site.get("layout", ""))
    if expected is None:
        add("content ops", f"Unknown layout '{site.get('layout', '')}'.", True)
    else:
        try:
            count = int(site.get("device_count", ""))
        except ValueError:
            count = None
        if count is None:
            add("content ops", "No device count.", True)
        elif count != expected:
            add("content ops", f"{count} devices for a {site['layout']} layout that needs {expected}.", True)

    pos = master.get("pos_ready", "").lower()
    if pos == "":
        add("client lead", "POS not confirmed on the master list.", True)
    elif pos != "yes":
        add("client lead", "POS not ready, so the store holds.", True)

    variant = master.get("menu_variant", "")
    if variant and variant not in groups.get("menu_variants", []):
        add("content ops", f"Menu variant '{variant}' has no site group.", False)

    if master.get("region", "") not in groups.get("regions", []):
        add("content ops", f"Region '{master.get('region', '')}' unknown; time zone can't be set.", True)

    return findings


def run(rollout: list[dict], master_rows: list[dict], layouts: dict, groups: dict) -> dict:
    master = {r["store_id"]: r for r in master_rows}
    findings, skipped, clear = [], [], []
    for site in rollout:
        if is_test_row(site):
            skipped.append(site["store_id"])
            continue
        result = check_site(site, master.get(site["store_id"]), layouts, groups)
        if result:
            findings.extend(result)
        else:
            clear.append(site["store_id"])
    by_owner = {owner: [f for f in findings if f["owner"] == owner] for owner in OWNERS}
    return {
        "checked": len(rollout) - len(skipped),
        "clear": clear,
        "skipped_test_rows": skipped,
        "blocking": sum(1 for f in findings if f["blocking"]),
        "by_owner": by_owner,
    }


def load_json(path: str):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)
