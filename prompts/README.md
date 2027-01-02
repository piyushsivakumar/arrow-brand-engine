# prompts/ — the weekly jobs

Each file is the full instruction for one scheduled job. They are generic: brand facts, channels, times and file IDs come from `config/`. Every job reads `rules.md` first.

| File | Role |
|---|---|
| `rules.md` | Shared rules every job follows |
| `weekly.md` | Writes, renders, checks and schedules next week |
| `health.md` | Daily failure check |
| `analyst.md` | Weekly results review |
| `strategist.md` | Monthly research refresh |
| `quality-gate.md` | Checklist run on every item |
