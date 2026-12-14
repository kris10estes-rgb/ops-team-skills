"""Ticket sweep: find exact duplicates and the tickets nobody is watching.

An integration opens a new ticket on every save, so one request can arrive as
several tickets. This module returns a plan. It changes nothing.

Merge rules (each one came out of a leadership review of the dry run):
  1. Only alert tickets merge. Updates and new requests never do.
  2. Different addresses never merge.
  3. The same store with a different experience never merges.
  4. Stores match by store number and state, never by name.
  5. Order and line must match exactly.

Actions the plan may propose: merge, cleanup.
Actions it never proposes, even with a yes: assign, close, reply, status change.
"""
from __future__ import annotations

import json
from collections import defaultdict
from datetime import date

ALLOWED_ACTIONS = {"merge", "cleanup"}
NEVER_ACTIONS = {"assign", "close", "reply", "change_status", "private_note"}


def merge_key(t: dict) -> tuple:
    return (
        t["store_number"].strip(),
        t["state"].strip().upper(),
        " ".join(t["address"].lower().split()),
        t["experience"].strip().lower(),
        str(t["order"]),
        str(t["line"]),
    )


def watch_flags(t: dict, today: date, waiting_days: int) -> list[str]:
    flags = []
    if t.get("reopened"):
        flags.append("reopened by a client reply")
    due = t.get("due")
    if due and date.fromisoformat(due) < today and t.get("status") != "closed":
        flags.append(f"past due since {due}")
    since = t.get("waiting_since")
    if since and (today - date.fromisoformat(since)).days >= waiting_days:
        flags.append(f"waiting since {since}")
    return flags


def plan(tickets: list[dict], today: date, waiting_days: int = 3) -> dict:
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for t in tickets:
        if t.get("kind") == "alert" and t.get("status") != "closed":
            groups[merge_key(t)].append(t)

    merges = []
    merged_ids = set()
    for key, items in groups.items():
        if len(items) < 2:
            continue
        items = sorted(items, key=lambda t: (t["created"], t["id"]))
        primary, dupes = items[0], items[1:]
        merges.append({
            "action": "merge",
            "primary": primary["id"],
            "duplicates": [d["id"] for d in dupes],
            "reason": f"store {key[0]} {key[1]}, order {key[4]} line {key[5]}",
        })
        merged_ids.update(d["id"] for d in dupes)

    # Look-alikes: same store and order, but a rule keeps them apart. Reported so a person sees why.
    near = defaultdict(list)
    for t in tickets:
        if t.get("kind") == "alert" and t.get("status") != "closed" and t["id"] not in merged_ids:
            near[(t["store_number"].strip(), str(t["order"]))].append(t)
    held = []
    for (store, order), items in near.items():
        keys = {merge_key(t) for t in items}
        if len(items) > 1 and len(keys) > 1:
            held.append({"store": store, "order": order, "tickets": sorted(t["id"] for t in items),
                         "reason": "same store and order, but address, experience, state or line differ"})

    cleanup = []
    for t in tickets:
        if t["id"] in merged_ids or t.get("status") == "closed":
            continue
        fixes = []
        expected = f"{t['store_number']} | {t['experience']} | Order {t['order']}"
        if t.get("subject") != expected:
            fixes.append({"field": "subject", "to": expected})
        if "integration" not in t.get("tags", []):
            fixes.append({"field": "tags", "add": "integration"})
        if fixes:
            cleanup.append({"action": "cleanup", "ticket": t["id"], "fixes": fixes})

    watch = []
    for t in tickets:
        flags = watch_flags(t, today, waiting_days)
        if flags:
            watch.append({"ticket": t["id"], "owner": t.get("owner", "unassigned"), "flags": flags})

    out = {"watch_first": watch, "merges": merges, "held_apart": held, "cleanup": cleanup}
    assert_allowed(out)
    return out


def assert_allowed(p: dict) -> None:
    """Guard: the plan can only ever contain merge and cleanup actions."""
    for section in ("merges", "cleanup"):
        for item in p[section]:
            if item["action"] not in ALLOWED_ACTIONS:
                raise ValueError(f"plan proposed a forbidden action: {item['action']}")


def load(path: str):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)
