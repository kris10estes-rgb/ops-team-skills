---
name: ticket-sweep
description: Sweeps the support queue for tickets a client reopened, tickets past due and tickets waiting too long, then plans merges for exact duplicates an integration created. Report only; merges run after a person approves them. Use for "sweep the queue" or "ticket sweep".
---

# Ticket sweep

An integration opens a new ticket on every save, so one request can show up as three or four tickets, and a client's reply can reopen a ticket nobody is watching. The sweep finds both. The plan comes from `ops_skills/sweep.py`.

## Steps

1. Export open tickets for the queue.
2. Run `python -m ops_skills sweep <tickets> --today <YYYY-MM-DD>`.
3. Report in this order:
   - Watch first: reopened, past due and waiting tickets, each with its owner.
   - Merges: the primary ticket and its duplicates, with the matching fields.
   - Held apart: look-alikes a rule kept separate, with the reason, so nobody merges them by hand later.
   - Cleanup: subject and tag fixes.
4. Carry out approved merges and cleanup only, then open each ticket to confirm it changed.

## Merge rules

These came out of the team leads' review of the first dry run.

1. Only alert tickets merge. Updates and new requests never do.
2. Different addresses never merge.
3. The same store with a different experience never merges.
4. Stores match by store number and state, never by name.
5. Order and line must match exactly.

## Team rules

- Report first. This skill reads and proposes; a person approves before anything changes.
- Completed means verified. A step counts as done only when the system itself shows it done, never because the tool call returned.
- Stay in your lane. Work only on the accounts and vertical the person running the skill owns, and route everything else to its owner.
- Every finding names its source (the ticket, the row, the export) so a reviewer can check it in one click.
- End with one numbered approval list, so the person can answer "approve 1, 3 and 4" and move on.

## Practice mode

Run on `examples/tickets.json` with `--today 2026-03-03`. The output must match `examples/expected/ticket_sweep.json`. The sample includes a near duplicate at a different address, a different experience at the same store, two identical updates and a closed ticket, and none of them may merge.

## Never, even with a yes

- Assign, close or reply to a ticket, or change its status. The sweep merges and cleans up; people own the conversation.
- Merge anything that breaks a merge rule, even when it looks obvious.
- Add a private note on the client's behalf.

## Time log

When the run ends, add one line to the team time log: date, skill name, items handled, and minutes it replaced if the person knows. Leave the minutes blank rather than guess.
