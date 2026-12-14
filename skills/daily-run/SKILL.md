---
name: daily-run
description: Runs the team's daily admin chain in one pass (meeting status, estimate review, ticket sweep) and ends with a single numbered approval list. Use when someone says "run my morning" or "daily run".
---

# Daily run

The daily run chains three skills that used to be three separate tabs and three separate habits. Each step is report only, and the run ends with one list the person approves line by line.

## Steps

1. Read today's meeting notes and pull every action item with an owner and a due date. Flag any item with no owner.
2. Run estimate-review on every quote waiting for this vertical's approval.
3. Run ticket-sweep on the queue: tickets to watch first, then duplicates to merge, then cleanup.
4. Merge the three reports into one numbered approval list, grouped by step, with anything blocking at the top.
5. Wait for the person's answer. Carry out only the numbers they approve, then show each one done in its own system.

If a step fails (a system is down, an export is empty), say so in its section and keep going. A partial run with an honest gap beats no run.

## Team rules

- Report first. This skill reads and proposes; a person approves before anything changes.
- Completed means verified. A step counts as done only when the system itself shows it done, never because the tool call returned.
- Stay in your lane. Work only on the accounts and vertical the person running the skill owns, and route everything else to its owner.
- Every finding names its source (the ticket, the row, the export) so a reviewer can check it in one click.
- End with one numbered approval list, so the person can answer "approve 1, 3 and 4" and move on.

## Practice mode

Run against the files in `examples/` instead of live systems. The run should match `examples/expected/estimate_review.json` and `examples/expected/ticket_sweep.json`. A new teammate runs practice mode until their approval list matches the answer key, then switches to live.

## Never, even with a yes

- Approve, send or close anything outside the approval list the person just answered.
- Act on another vertical's quotes or tickets.
- Run unattended. The daily run starts when a person starts it.

## Time log

When the run ends, add one line to the team time log: date, skill name, items handled, and minutes it replaced if the person knows. Leave the minutes blank rather than guess.
