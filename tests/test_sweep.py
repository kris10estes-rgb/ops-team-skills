import copy
import json
from datetime import date

import pytest

from conftest import EXAMPLES, expected
from ops_skills import sweep

TICKETS = json.loads((EXAMPLES / "tickets.json").read_text())
TODAY = date(2026, 3, 3)


def base(**changes):
    t = copy.deepcopy(TICKETS[0])
    t.update(changes)
    return t


def merged_ids(plan):
    return {d for m in plan["merges"] for d in m["duplicates"]}


def test_matches_answer_key():
    assert sweep.plan(TICKETS, TODAY) == expected("ticket_sweep.json")


def test_exact_duplicates_merge_into_the_oldest():
    plan = sweep.plan(TICKETS, TODAY)
    assert plan["merges"][0]["primary"] == 5101
    assert plan["merges"][0]["duplicates"] == [5102, 5103]


def test_whitespace_and_case_in_address_still_match():
    a = base(id=1)
    b = base(id=2, created="2026-03-02T09:30", address="  120 HARBOR   st ")
    assert merged_ids(sweep.plan([a, b], TODAY)) == {2}


@pytest.mark.parametrize("field, value", [
    ("address", "9 King St"),
    ("experience", "Dining room"),
    ("state", "IN"),
    ("line", "4"),
    ("order", "99999"),
    ("kind", "update"),
    ("status", "closed"),
])
def test_merge_rules_keep_tickets_apart(field, value):
    a = base(id=1)
    b = base(id=2, created="2026-03-02T09:30", **{field: value})
    assert sweep.plan([a, b], TODAY)["merges"] == []


def test_updates_never_merge_in_the_sample():
    assert not merged_ids(sweep.plan(TICKETS, TODAY)) & {5107, 5108}


def test_watch_flags():
    watch = {w["ticket"]: w["flags"] for w in sweep.plan(TICKETS, TODAY)["watch_first"]}
    assert watch[5109] == ["reopened by a client reply"]
    assert watch[5110] == ["past due since 2026-02-28"]
    assert watch[5111] == ["waiting since 2026-02-26"]


def test_waiting_threshold():
    t = base(id=1, kind="request", waiting_since="2026-03-01")
    assert sweep.plan([t], TODAY, waiting_days=3)["watch_first"] == []
    assert sweep.plan([t], TODAY, waiting_days=2)["watch_first"][0]["ticket"] == 1


def test_plan_only_contains_allowed_actions():
    plan = sweep.plan(TICKETS, TODAY)
    actions = {m["action"] for m in plan["merges"]} | {c["action"] for c in plan["cleanup"]}
    assert actions <= sweep.ALLOWED_ACTIONS
    assert not actions & sweep.NEVER_ACTIONS


def test_guard_rejects_a_forbidden_action():
    with pytest.raises(ValueError):
        sweep.assert_allowed({"merges": [{"action": "close"}], "cleanup": []})
