import json

import pytest

from conftest import EXAMPLES, expected
from ops_skills import estimate

CARD = json.loads((EXAMPLES / "rate_card.json").read_text())
QUOTES = json.loads((EXAMPLES / "quotes.json").read_text())


def quote(lines, vertical="food", qid="Q-T"):
    return {"id": qid, "vertical": vertical, "lines": lines}


def test_matches_answer_key():
    assert estimate.review_all(QUOTES, CARD, "food") == expected("estimate_review.json")


def test_every_verdict_appears_in_the_sample():
    verdicts = {v["verdict"] for v in estimate.review_all(QUOTES, CARD, "food")}
    assert verdicts == {"approve", "send_back", "decide", "route"}


@pytest.mark.parametrize("hours, verdict", [(6, "approve"), (6.5, "approve"), (5.75, "send_back")])
def test_floor_is_a_floor(hours, verdict):
    q = quote([{"work_type": "menu_build", "devices": 12, "hours": hours}])
    assert estimate.review_quote(q, CARD, "food").verdict == verdict


def test_line_minimum_applies_to_small_jobs():
    q = quote([{"work_type": "promo_build", "devices": 1, "hours": 0.5}])
    v = estimate.review_quote(q, CARD, "food")
    assert v.verdict == "send_back"
    assert "floor is 1 h" in v.note


def test_never_proposes_fewer_hours():
    q = quote([
        {"work_type": "menu_build", "devices": 2, "hours": 40},
        {"work_type": "project_management", "hours": 6},
    ])
    v = estimate.review_quote(q, CARD, "food")
    assert v.verdict == "approve"
    assert v.note == CARD["standard_note"]


def test_missing_device_count_goes_to_a_person():
    q = quote([{"work_type": "menu_build", "hours": 4}])
    assert estimate.review_quote(q, CARD, "food").verdict == "decide"


def test_large_quote_without_pm_line_goes_to_a_person():
    q = quote([{"work_type": "menu_build", "devices": 20, "hours": 10}])
    v = estimate.review_quote(q, CARD, "food")
    assert v.verdict == "decide"
    assert "project management" in v.note


def test_pm_line_under_floor_is_sent_back():
    q = quote([
        {"work_type": "menu_build", "devices": 20, "hours": 10},
        {"work_type": "project_management", "hours": 1},
    ])
    v = estimate.review_quote(q, CARD, "food")
    assert v.verdict == "send_back"
    assert "project_management" in v.gaps[0]


def test_other_vertical_is_routed_even_when_clean():
    q = quote([{"work_type": "menu_build", "devices": 2, "hours": 2}], vertical="media")
    v = estimate.review_quote(q, CARD, "food")
    assert v.verdict == "route"
    assert v.route_to == "Media vertical lead"
