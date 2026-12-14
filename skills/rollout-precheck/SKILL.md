---
name: rollout-precheck
description: Report-only check of every site in an upcoming rollout against the store master list, the layout device counts and the site groups. Sorts each finding by the team that owns the fix. Use the day before install, or for "precheck the rollout".
---

# Rollout pre-check

Install days fail for boring reasons: a store that was never approved to install, a layout with one screen missing, a point of sale that isn't ready. Every one of those is already written down somewhere. This check reads the lists the team already holds and puts the gaps in front of the right owner a day early.

## Steps

1. Get tomorrow's rollout list and the current store master export.
2. Run `python -m ops_skills precheck <rollout> <master> <layouts> <groups>`.
3. Send each owner their findings:
   - project team: approval to install and schedule.
   - content ops: device count against layout, menu variants, regions.
   - client lead: anything only the client can confirm.
4. A non-zero exit code means at least one site is blocked. Say how many, and which.

Test and lab rows are skipped and listed, so nobody wonders where they went.

## Team rules

- Report first. This skill reads and proposes; a person approves before anything changes.
- Completed means verified. A step counts as done only when the system itself shows it done, never because the tool call returned.
- Stay in your lane. Work only on the accounts and vertical the person running the skill owns, and route everything else to its owner.
- Every finding names its source (the ticket, the row, the export) so a reviewer can check it in one click.
- End with one numbered approval list, so the person can answer "approve 1, 3 and 4" and move on.

## Practice mode

Run on the sample rollout in `examples/`. The output must match `examples/expected/rollout_precheck.json`, with 4 sites clear, 6 blocking findings and 1 test row skipped.

## Never, even with a yes

- Change the store master list, the rollout list or a device. This skill reads only.
- Mark a site ready. Owners clear their own findings.

## Time log

When the run ends, add one line to the team time log: date, skill name, items handled, and minutes it replaced if the person knows. Leave the minutes blank rather than guess.
