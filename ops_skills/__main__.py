"""Command line: python -m ops_skills <command> [paths]

Every command reads files and prints JSON. None of them writes to a live system.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from . import estimate, lint, precheck, reconcile, site_import, sweep


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ops_skills")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("estimate", help="review quotes against a rate card")
    p.add_argument("quotes")
    p.add_argument("rate_card")
    p.add_argument("--vertical", required=True)

    p = sub.add_parser("sweep", help="plan merges and flag tickets to watch")
    p.add_argument("tickets")
    p.add_argument("--today", required=True, help="YYYY-MM-DD")

    p = sub.add_parser("precheck", help="check a rollout list before install day")
    p.add_argument("rollout")
    p.add_argument("master")
    p.add_argument("layouts")
    p.add_argument("groups")

    p = sub.add_parser("reconcile", help="check a menu comp against a price export")
    p.add_argument("board")
    p.add_argument("export")

    p = sub.add_parser("site-import", help="build a site import file")
    p.add_argument("sites")
    p.add_argument("zones")
    p.add_argument("--client", required=True)
    p.add_argument("--live", default="", help="comma-separated codes already live")

    p = sub.add_parser("lint", help="check every SKILL.md has the shared guardrails")
    p.add_argument("root", nargs="?", default=".")

    args = parser.parse_args(argv)
    code = 0

    if args.cmd == "estimate":
        out = estimate.review_all(estimate.load(args.quotes), estimate.load(args.rate_card), args.vertical)
    elif args.cmd == "sweep":
        out = sweep.plan(sweep.load(args.tickets), date.fromisoformat(args.today))
    elif args.cmd == "precheck":
        out = precheck.run(precheck.read_csv(args.rollout), precheck.read_csv(args.master),
                           precheck.load_json(args.layouts), precheck.load_json(args.groups))
        code = 1 if out["blocking"] else 0
    elif args.cmd == "reconcile":
        results = reconcile.check(reconcile.read_csv(args.board), reconcile.read_csv(args.export))
        out = {"summary": reconcile.summary(results), "results": results}
    elif args.cmd == "site-import":
        zones = json.loads(Path(args.zones).read_text(encoding="utf-8"))
        live = {c.strip() for c in args.live.split(",") if c.strip()}
        out = site_import.build(site_import.read_csv(args.sites), live, zones, args.client)
    else:
        problems = lint.check_all(Path(args.root))
        out = {"problems": problems}
        code = 1 if problems else 0

    json.dump(out, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
