---
name: site-import-builder
description: Turns a list of new store addresses into a bulk-import file for the content system, with time zones set from the state or province. Leaves out sites already live and stops on any site it can't place. Use for "build the site import" or new store openings.
---

# Site import builder

New stores arrive as an address list. The content system wants one row per site with a code, a name and a time zone. Typing those by hand is how a store ends up running breakfast at dinner time. The file comes from `ops_skills/site_import.py`.

## Steps

1. Get the new store list and the codes already live.
2. Run `python -m ops_skills site-import <sites> <zones> --client "<name>" --live <codes>`.
3. If ready is false, send the problems back before building anything. A missing time zone is never defaulted.
4. Hand the person the import file. They review it and run the import.

## Team rules

- Report first. This skill reads and proposes; a person approves before anything changes.
- Completed means verified. A step counts as done only when the system itself shows it done, never because the tool call returned.
- Stay in your lane. Work only on the accounts and vertical the person running the skill owns, and route everything else to its owner.
- Every finding names its source (the ticket, the row, the export) so a reviewer can check it in one click.
- End with one numbered approval list, so the person can answer "approve 1, 3 and 4" and move on.

## Practice mode

Run on `examples/new_sites.csv` with `examples/time_zones.json` and `--live 001`. The output must match `examples/expected/site_import.json`: 3 rows, 1 site skipped as live, and 2 problems (a province with no time zone and a duplicate row).

## Never, even with a yes

- Run the import. The file is the output; a person loads it.
- Guess a time zone.

## Time log

When the run ends, add one line to the team time log: date, skill name, items handled, and minutes it replaced if the person knows. Leave the minutes blank rather than guess.
