---
name: estimate-review
description: Reviews quotes waiting for approval against the team rate card. Approves quotes that meet the floor, sends back shortfalls with a note, and routes anything the rules can't settle to a person. Use for "review my quotes" or "quote approvals".
---

# Estimate review

Sales quotes the work; the team that does the work approves the hours. The rate card sets a floor per work type, so this review is mostly arithmetic, and the arithmetic lives in `ops_skills/estimate.py` where it is tested.

## Steps

1. Pull every quote waiting for this vertical's approval.
2. Run `python -m ops_skills estimate <quotes> <rate_card> --vertical <yours>`.
3. Read each verdict:
   - approve: the standard note goes on the quote.
   - send_back: the note lists each line under the floor and the floor it needs.
   - decide: a person reads the quote. Unknown work types and missing device counts land here.
   - route: the quote belongs to another vertical; name its approver.
4. Put every verdict on the approval list. Nothing posts until the person approves its number.

## Rules the code enforces

- The rate card is a floor, not a ceiling. Hours above it are approved as quoted; the review never proposes cutting hours.
- Quotes over the size threshold need a project management line at a set percentage of the other hours.
- A quote for another vertical is never approved here, even when its math is clean.

## Team rules

- Report first. This skill reads and proposes; a person approves before anything changes.
- Completed means verified. A step counts as done only when the system itself shows it done, never because the tool call returned.
- Stay in your lane. Work only on the accounts and vertical the person running the skill owns, and route everything else to its owner.
- Every finding names its source (the ticket, the row, the export) so a reviewer can check it in one click.
- End with one numbered approval list, so the person can answer "approve 1, 3 and 4" and move on.

## Practice mode

Run on `examples/quotes.json` with `examples/rate_card.json` and `--vertical food`. The output must match `examples/expected/estimate_review.json` exactly. The sample set covers each verdict at least once.

## Never, even with a yes

- Lower the hours on a quote.
- Approve a quote for another vertical.
- Change the rate card. Rate changes go through the team lead.

## Time log

When the run ends, add one line to the team time log: date, skill name, items handled, and minutes it replaced if the person knows. Leave the minutes blank rather than guess.
