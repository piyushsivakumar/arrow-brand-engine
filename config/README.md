# config/ — everything specific to Arrow Janitor Service

The engine code (`engine/`) and job prompts (`prompts/`) are generic. Everything that makes this *Arrow's* engine lives here, so another brand can reuse the rest by swapping this folder.

| File | What it holds | Live source |
|---|---|---|
| `brand.json` | Name, website, tagline, colours, font, logo, voice, video sizes. Read by the renderer. | Brand Bible section 6 |
| `accounts.json` | Social channels, Buffer account, Drive file IDs, owner, time zone. No keys. | Drive / owner |
| `schedule.json` | When each job runs and on which model. | Engine Rules doc |
| `engine-settings.csv` | Copy of the Content Calendar sheet's **Config** tab (PAUSE_ALL, budget, posts per week, targets). | Sheet Config tab |
| `brand-bible.md` | Who we are, audience, Approved Facts, Never list, voice, look, hashtags. | Drive doc |
| `format-and-hook-library.md` | Reel series, LinkedIn formats, hook bank, quality checklist. | Drive doc |
| `learnings.md` | What our own numbers have proven (max 15 rules). | Drive doc |
| `assets/` | Logo and the Plus Jakarta Sans font (SIL Open Font License, see `assets/fonts/OFL.txt`). | project files `logo/` |
| `docs/` | Inventory of every part and where it lives; architecture flowchart. | — |
| `specs/` | Content specs the renderer turns into reels and carousels (week 1 examples). | Producer job output |
| `captions/` | Captions per week. | Producer job output |

The Drive docs and the sheet are the live source of truth. The `.md` and `.csv` copies here are snapshots for portability; if they disagree, Drive wins.
