# prompts/ — the weekly jobs

Each file is the full instruction for one scheduled job. They are generic: brand facts, channels, times and file IDs come from `config/`. Every job reads `rules.md` first.

| File | Role | When (see `config/schedule.json`) |
|---|---|---|
| `rules.md` | Shared rules every job follows | always |
| `producer.md` | Plans, writes, checks and renders next week's posts | weekly, Sunday |
| `strategist.md` | Monthly research refresh of the hook library | first Sunday of the month |
| `quality-gate.md` | Checklist the Producer runs on every item | inside the Producer job |
| `publisher.md` | Schedules approved posts through Buffer | weekly, Monday morning |
| `analyst.md` | Pulls stats, rewrites Learnings, proposes a test | weekly, Monday |

These were written from the "Engine Rules and Role Cards" Drive doc (v1.0, 2026-12-14). As of 2026-12-16 none of them is set up as a scheduled task yet: week 1 is run by hand first.
