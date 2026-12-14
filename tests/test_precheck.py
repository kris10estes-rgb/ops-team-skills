from conftest import EXAMPLES, expected
from ops_skills import precheck
from ops_skills.__main__ import main

ROLLOUT = precheck.read_csv(EXAMPLES / "rollout.csv")
MASTER = precheck.read_csv(EXAMPLES / "store_master.csv")
LAYOUTS = precheck.load_json(EXAMPLES / "layouts.json")
GROUPS = precheck.load_json(EXAMPLES / "groups.json")


def run():
    return precheck.run(ROLLOUT, MASTER, LAYOUTS, GROUPS)


def findings_for(store_id):
    return [f for group in run()["by_owner"].values() for f in group if f["store_id"] == store_id]


def test_matches_answer_key():
    assert run() == expected("rollout_precheck.json")


def test_counts():
    out = run()
    assert out["checked"] == 11
    assert out["blocking"] == 6
    assert out["clear"] == ["001", "002", "003", "020"]
    assert out["skipped_test_rows"] == ["900"]


def test_each_problem_lands_with_its_owner():
    assert findings_for("005")[0]["owner"] == "project team"
    assert findings_for("008")[0]["owner"] == "content ops"
    assert findings_for("009")[0]["owner"] == "client lead"


def test_unknown_store_stops_without_further_checks():
    found = findings_for("031")
    assert len(found) == 1 and found[0]["blocking"]


def test_menu_variant_gap_is_a_warning_not_a_block():
    found = findings_for("016")
    assert found and not any(f["blocking"] for f in found)


def test_missing_device_count_blocks():
    site = {"store_id": "001", "store_name": "x", "layout": "dining_3", "device_count": ""}
    master = {r["store_id"]: r for r in MASTER}["001"]
    found = precheck.check_site(site, master, LAYOUTS, GROUPS)
    assert found[0]["finding"] == "No device count."


def test_cli_exit_code_signals_a_block(capsys):
    code = main(["precheck", str(EXAMPLES / "rollout.csv"), str(EXAMPLES / "store_master.csv"),
                 str(EXAMPLES / "layouts.json"), str(EXAMPLES / "groups.json")])
    capsys.readouterr()
    assert code == 1
