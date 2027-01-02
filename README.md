# arrow-brand-engine

The organic social media engine for **Arrow Janitor Service**: it plans, writes, renders, schedules and reviews short videos and LinkedIn carousels for Instagram, Facebook and LinkedIn, with posts publishing automatically and the owner correcting after the fact.

The code and job prompts are generic. Everything about Arrow (brand voice, approved facts, accounts, colours, schedule) is in [`config/`](config/README.md), so the rest can be compared with the template repo `piyushsivakumar/brand-engine`.

## How it works

A weekly job writes one file, `config/weeks/<monday>.json`, with every post for the week. `engine/build_week.py` turns it into videos, images and PDFs, runs the quality gates and sends them to Buffer (as drafts or scheduled, see `config/settings.json`). A daily job checks for failures and a Monday job reviews results.

```bash
bash engine/setup.sh
python3 engine/build_week.py config/weeks/2027-01-04.json --mode none   # render and check only
python3 engine/build_week.py config/weeks/2027-01-04.json --mode draft  # also save to Buffer as drafts
```

Also here: `apps_script/Reviews.gs` (review request emails) and `apps_script/Photos.gs` (Google photo uploads, needs API access).

## What it connects to

| Service | Used for | Secret |
|---|---|---|
| Google Drive + Sheets | The 4 source files and the Content Calendar (IDs in `config/accounts.json`) | Claude's Google connectors |
| Buffer (Arrow's own account) | Scheduling posts and reading stats | `BUFFER_ARROW_API_KEY` |
| Chatterbox TTS | Free AI voice, runs locally | none |
| HyperFrames | Renders the reels | none |
| Lead tracker (sales engine) | Counting quote requests from social, read-only | Claude's Google connectors |

## Status (2026-12-31)

- All platforms run in draft mode until the owner approves the dry run.
