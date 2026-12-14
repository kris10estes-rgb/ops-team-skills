---
name: price-reconcile
description: Checks a menu comp against the point of sale price export before a menu board is built. Flags price mismatches, missing items, inactive items and names that match more than one code. Use before any menu build, or for "check the prices".
---

# Price reconcile

A wrong price on a menu board is a support ticket a week after launch. Catching it costs one comparison before the build. The comparison lives in `ops_skills/reconcile.py`.

## Steps

1. Get the menu comp (what the boards should show) and a fresh price export.
2. Run `python -m ops_skills reconcile <comp> <export>`.
3. Read the summary. The build starts only when ready_to_build is true or a person accepts each open line.
4. Send mismatches, missing items and inactive items to the client lead with the slot and the code. Ambiguous names need a size or a code on the comp.

## Rules the code enforces

- Names are decoded before matching, because exports sometimes arrive HTML-encoded twice.
- Zero-price lines (toppings, flavors, headers) are valid and never flagged as mismatches.
- One name with several active codes is ambiguous until a size or code settles it. The check never picks one.

## Team rules

- Report first. This skill reads and proposes; a person approves before anything changes.
- Completed means verified. A step counts as done only when the system itself shows it done, never because the tool call returned.
- Stay in your lane. Work only on the accounts and vertical the person running the skill owns, and route everything else to its owner.
- Every finding names its source (the ticket, the row, the export) so a reviewer can check it in one click.
- End with one numbered approval list, so the person can answer "approve 1, 3 and 4" and move on.

## Practice mode

Run on `examples/menu_comp.csv` and `examples/price_export.csv`. The output must match `examples/expected/price_reconcile.json`: 5 ok, 1 mismatch, 1 inactive, 2 ambiguous, 1 missing.

## Never, even with a yes

- Change a price in the export or on a board to make them match. The client sets prices.
- Pick a code for an ambiguous item.

## Time log

When the run ends, add one line to the team time log: date, skill name, items handled, and minutes it replaced if the person knows. Leave the minutes blank rather than guess.
