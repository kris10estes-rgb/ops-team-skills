import pytest

from conftest import EXAMPLES, expected
from ops_skills import reconcile

BOARD = reconcile.read_csv(EXAMPLES / "menu_comp.csv")
EXPORT = reconcile.read_csv(EXAMPLES / "price_export.csv")


def test_matches_answer_key():
    results = reconcile.check(BOARD, EXPORT)
    assert {"summary": reconcile.summary(results), "results": results} == expected("price_reconcile.json")


@pytest.mark.parametrize("raw, clean", [
    ("Kids &amp;amp; Co Meal", "kids & co meal"),
    ("Harbor&nbsp;Classic®", "harbor classic"),
    ("<b>Double</b> Harbor", "double harbor"),
])
def test_names_are_decoded_before_matching(raw, clean):
    assert reconcile.clean(raw) == clean


def test_size_settles_an_ambiguous_name():
    board = [{"slot": "s", "item": "Lemonade", "size": "Large", "code": "", "price": "2.89"}]
    assert reconcile.check(board, EXPORT)[0]["status"] == "ok"


def test_zero_price_lines_are_not_mismatches():
    board = [{"slot": "s", "item": "Extra Pickles", "size": "", "code": "", "price": "0.50"}]
    assert reconcile.check(board, EXPORT)[0]["status"] == "ok"


def test_unknown_code_is_missing():
    board = [{"slot": "s", "item": "Anything", "size": "", "code": "Z999", "price": ""}]
    result = reconcile.check(board, EXPORT)[0]
    assert result["status"] == "missing" and "Z999" in result["detail"]


def test_not_ready_until_every_line_is_ok():
    assert reconcile.summary(reconcile.check(BOARD, EXPORT))["ready_to_build"] is False
    ok_only = [r for r in BOARD if r["item"] in ("Harbor Classic", "Smokehouse Stack")]
    assert reconcile.summary(reconcile.check(ok_only, EXPORT))["ready_to_build"] is True
