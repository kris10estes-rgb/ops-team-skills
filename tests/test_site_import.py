import csv
import io
import json

from conftest import EXAMPLES, expected
from ops_skills import site_import

SITES = site_import.read_csv(EXAMPLES / "new_sites.csv")
ZONES = json.loads((EXAMPLES / "time_zones.json").read_text())


def build():
    return site_import.build(SITES, {"001"}, ZONES, "Harbor Street Burgers")


def test_matches_answer_key():
    assert build() == expected("site_import.json")


def test_live_sites_are_left_out():
    out = build()
    assert out["skipped_live"] == ["001"]
    assert "001" not in {r["site_code"] for r in out["rows"]}


def test_missing_time_zone_stops_the_build():
    out = build()
    assert out["ready"] is False
    assert any("time zone" in p["problem"] for p in out["problems"])


def test_state_case_is_normalized():
    row = next(r for r in build()["rows"] if r["site_code"] == "025")
    assert row["state"] == "KY" and row["time_zone"] == "America/Kentucky/Louisville"


def test_csv_has_the_import_columns():
    text = site_import.to_csv(build()["rows"])
    reader = csv.DictReader(io.StringIO(text))
    assert reader.fieldnames == site_import.COLUMNS
    assert len(list(reader)) == 3
