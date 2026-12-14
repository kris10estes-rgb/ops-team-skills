# Install

## Requirements

- Claude Code
- Python 3.11 or newer for the helper scripts and tests

## Add the plugin

From a local clone:

```bash
git clone https://github.com/kris10estes-rgb/ops-team-skills.git
cd ops-team-skills
claude --plugin-dir .
```

That loads the plugin for the session. The skills then show up by name (daily-run, estimate-review and so on), and Claude picks one when a request matches its description.

## Run the helpers directly

Every check also runs from the command line and prints JSON:

```bash
python -m ops_skills estimate examples/quotes.json examples/rate_card.json --vertical food
python -m ops_skills sweep examples/tickets.json --today 2026-03-03
python -m ops_skills precheck examples/rollout.csv examples/store_master.csv examples/layouts.json examples/groups.json
python -m ops_skills reconcile examples/menu_comp.csv examples/price_export.csv
python -m ops_skills site-import examples/new_sites.csv examples/time_zones.json --client "Harbor Street Burgers" --live 001
python -m ops_skills lint .
```

## Run the tests

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```
