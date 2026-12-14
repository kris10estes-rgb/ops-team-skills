# ops-team-skills

[![CI](https://github.com/kris10estes-rgb/ops-team-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/kris10estes-rgb/ops-team-skills/actions/workflows/ci.yml)

Eight Claude Code skills that take a content operations team's daily admin (quote approvals, ticket cleanup, rollout checks, price checks, site imports) and turn it into one approval list a person reads and answers. This is a generic rebuild of a plugin I designed and run with my own team, written from scratch with made-up sample data and no employer or client detail.

## The problem

Operations teams lose hours to work that is mostly lookups and comparisons: checking quoted hours against a rate card, finding the three tickets an integration opened for one request, noticing that tomorrow's install site was never approved. The checks are simple, but they happen in five systems, so they get skipped or done late.

## What it does

- **daily-run:** chains meeting status, estimate review and the ticket sweep, and ends with one numbered approval list.
- **estimate-review:** checks quoted hours against the rate card floor, approves what meets it, sends back shortfalls with a note and routes other verticals' quotes to their approver.
- **ticket-sweep:** flags reopened, past due and waiting tickets, and plans merges for exact duplicates under five written merge rules.
- **rollout-precheck:** checks every site in a rollout against the store master, layout device counts and site groups, and sorts findings by the team that owns the fix.
- **price-reconcile:** compares a menu comp with the price export before a board is built.
- **site-import-builder:** turns an address list into an import file with time zones, and stops on any site it can't place.
- **ticket-triage:** matches a ticket to a runbook, names the owner and drafts the reply for a person to send.
- **bulk-update-loop:** applies one approved change record by record and verifies each before the next.

## How it's built

Each skill's judgment lives in its `SKILL.md`. The arithmetic and list comparisons that should never depend on judgment live in the `ops_skills` Python package, where they are tested against fixed answer keys in `examples/expected/`.

Every skill carries the same guardrails, and the lint test fails the build if one drops them:

- **Team rules:** report first, completed means verified, stay in your lane, cite the source, one approval list. See [docs/team-rules.md](docs/team-rules.md).
- **Practice mode:** each skill runs against sample data with a known answer, so a new teammate can match the key before going live.
- **Never, even with a yes:** the actions each skill leaves with people no matter who approves, such as replying to a client, closing a ticket or changing a price.
- **Time log:** each run logs what it handled, and the minutes it replaced only when someone knows them.

## Sample data

Everything in `examples/` is invented for a fictional chain, Harbor Street Burgers, with 24 stores across six states and provinces. The samples are built to trip each rule at least once: a near duplicate ticket at a different address, a layout one screen short, a menu item with two active codes, a province with no time zone.

## Try it

```bash
python -m ops_skills sweep examples/tickets.json --today 2026-03-03
python -m ops_skills precheck examples/rollout.csv examples/store_master.csv examples/layouts.json examples/groups.json
```

Full commands and plugin install steps are in [docs/install.md](docs/install.md). How the original team adopted it, and what stayed with people, is in [docs/adoption.md](docs/adoption.md).

## Tests

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

CI runs the tests and the skill lint on every push and pull request.
