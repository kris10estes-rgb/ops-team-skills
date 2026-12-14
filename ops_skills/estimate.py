"""Estimate review: quoted hours against a rate card.

The rate card is a floor, not a ceiling. Hours at or above it are approved as
quoted, and the review never proposes cutting hours. Only a shortfall, an
unknown line or a missing required line comes back for a person.

Verdicts:
  approve    every line meets the floor; the standard note is attached
  send_back  at least one line is under the floor; the note names each gap
  decide     something the rules can't settle (unknown work type, no device
             count, missing project management line)
  route      the quote belongs to another vertical; hand it to that approver
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field


@dataclass
class Verdict:
    quote_id: str
    verdict: str
    note: str
    gaps: list[str] = field(default_factory=list)
    route_to: str | None = None

    def as_dict(self) -> dict:
        out = {"quote_id": self.quote_id, "verdict": self.verdict, "note": self.note}
        if self.gaps:
            out["gaps"] = self.gaps
        if self.route_to:
            out["route_to"] = self.route_to
        return out


def floor_hours(rate: dict, devices: int) -> float:
    """Minimum hours for a line: per-device rate times devices, never under the line minimum."""
    hours = rate.get("hours_per_device", 0) * devices
    return round(max(hours, rate.get("min_hours", 0)), 2)


def pm_floor(card: dict, other_hours: float) -> float:
    rule = card["project_management"]
    return round(max(math.ceil(other_hours * rule["percent"] * 4) / 4, rule["min_hours"]), 2)


def review_quote(quote: dict, card: dict, user_vertical: str) -> Verdict:
    qid = quote["id"]
    vertical = quote.get("vertical", "")
    approver = card["approvers"].get(vertical)

    if vertical != user_vertical:
        return Verdict(qid, "route", f"Belongs to the {vertical or 'unknown'} vertical; hand to its approver.",
                       route_to=approver)

    gaps: list[str] = []
    decisions: list[str] = []
    other_hours = 0.0
    pm_line = None

    for line in quote.get("lines", []):
        kind = line.get("work_type")
        if kind == "project_management":
            pm_line = line
            continue
        rate = card["work_types"].get(kind)
        if rate is None:
            decisions.append(f"Unknown work type '{kind}': no rate on the card.")
            continue
        devices = line.get("devices")
        if not isinstance(devices, int) or devices < 0:
            decisions.append(f"{kind}: no device count, so the floor can't be checked.")
            continue
        need = floor_hours(rate, devices)
        have = float(line.get("hours", 0))
        other_hours += have
        if have < need:
            gaps.append(f"{kind}: quoted {have:g} h, rate card floor is {need:g} h for {devices} devices.")

    needs_pm = other_hours >= card["project_management"]["required_over_hours"]
    if needs_pm and pm_line is None:
        decisions.append("No project management line on a quote this size.")
    elif pm_line is not None:
        need = pm_floor(card, other_hours)
        have = float(pm_line.get("hours", 0))
        if have < need:
            gaps.append(f"project_management: quoted {have:g} h, floor is {need:g} h.")

    if decisions:
        return Verdict(qid, "decide", " ".join(decisions), gaps)
    if gaps:
        return Verdict(qid, "send_back", "Hours are under the rate card floor. " + " ".join(gaps), gaps)
    return Verdict(qid, "approve", card["standard_note"])


def review_all(quotes: list[dict], card: dict, user_vertical: str) -> list[dict]:
    return [review_quote(q, card, user_vertical).as_dict() for q in quotes]


def load(path: str):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)
