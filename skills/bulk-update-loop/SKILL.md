---
name: bulk-update-loop
description: Applies one approved change across a list of records in the content system, one record at a time, and verifies each before moving on. Stops at the first record that doesn't verify. Use for repetitive changes such as activating a list of backup players.
---

# Bulk update loop

Some changes have to go through a screen one record at a time. The loop does them in order and checks each one in the system before it starts the next, so a failure stops at record 4 instead of quietly breaking records 4 through 40.

## Steps

1. Confirm the exact change and the exact list with the person. Show the count.
2. Do record 1, then open it and confirm the change shows.
3. Continue one record at a time. After each, log the record and what the system showed.
4. On the first record that doesn't verify, stop and report it with everything done so far.
5. End with a table: done and verified, failed, not started.

## Team rules

- Report first. This skill reads and proposes; a person approves before anything changes.
- Completed means verified. A step counts as done only when the system itself shows it done, never because the tool call returned.
- Stay in your lane. Work only on the accounts and vertical the person running the skill owns, and route everything else to its owner.
- Every finding names its source (the ticket, the row, the export) so a reviewer can check it in one click.
- End with one numbered approval list, so the person can answer "approve 1, 3 and 4" and move on.

## Practice mode

Run on a short list of test records first. The loop must stop on a record seeded to fail and leave every record after it untouched.

## Never, even with a yes

- Change a record that isn't on the approved list, or make a change other than the approved one.
- Skip verification to go faster.
- Keep going past a record that failed.

## Time log

When the run ends, add one line to the team time log: date, skill name, items handled, and minutes it replaced if the person knows. Leave the minutes blank rather than guess.
