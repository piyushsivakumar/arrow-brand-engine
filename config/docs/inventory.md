# Inventory: every part of the Arrow brand engine and where it lives

Checked 2026-12-16. "In repo" means a copy is committed here. Live copies outside the repo were not changed.

## Code

| Part | Lives today | In repo |
|---|---|---|
| Reel renderer `render.py` (Pexels clips + voice + Pillow overlays + FFmpeg) | Project files `social-engine/engine/` | `engine/render.py` (made generic) |
| LinkedIn carousel builder `carousel.py` | same | `engine/carousel.py` (made generic) |
| Voice `tts.py` (Kokoro ONNX) | same | `engine/tts.py` (paths now configurable) |
| Brand config loader | new | `engine/brand.py` |
| Python dependencies | not written down before | `requirements.txt` |

## Content and assets

| Part | Lives today | In repo |
|---|---|---|
| Week 1 specs W01-R1/R2/R3/L1 | Project files `social-engine/engine/specs/` | `config/specs/` |
| Week 1 captions | Project files `social-engine/renders/W01/captions.md` | `config/captions/W01.md` |
| Logo (transparent PNG) | Project files `logo/` and `social-engine/engine/` | `config/assets/logo.png` |
| Font Plus Jakarta Sans | Project files `social-engine/engine/fonts/` | `config/assets/fonts/` (with its OFL licence) |
| Rendered reels, PDF, covers (about 5 MB) | Project files `social-engine/renders/W01/`, Drive Renders folder | **Not committed** (large media; `.gitignore` blocks it) |
| Architecture flowchart | Project files `social-engine/flowchart.html` + artifact | `config/docs/flowchart.html` |

## Prompts and rules

| Part | Lives today | In repo |
|---|---|---|
| Engine Rules and Role Cards (Producer, Publisher, Analyst, Strategist) | Drive doc | `prompts/` (generic) + `config/schedule.json` (Arrow times/models) |
| Scheduled tasks for the 3 jobs | **Not created yet** (checked: no scheduled tasks in the project) | `config/schedule.json` has the planned times |
| Skills | None exist for the brand engine | — |

## Brand source files (Drive folder "06 Social Engine")

| Part | Lives today | In repo |
|---|---|---|
| Brand Bible (Approved Facts, voice, look) | Drive doc | `config/brand-bible.md` (snapshot) + `config/brand.json` (look) |
| Format and Hook Library | Drive doc | `config/format-and-hook-library.md` (snapshot) |
| Learnings (max 15) | Drive doc | `config/learnings.md` (snapshot) |
| Content Calendar sheet, 10 tabs | Google Sheet | `sheets/content-calendar/*.csv` (headers + 3 invented rows); Config tab values in `config/engine-settings.csv` |

## Accounts and secrets

| Part | Lives today | In repo |
|---|---|---|
| Buffer account for Arrow (info@) | Buffer | named in `config/accounts.json` |
| `BUFFER_ARROW_API_KEY`, `PEXELS_API_KEY` | Claude cloud environment (owner adds them) | names only, in `.env.example` |
| Kokoro voice model files (~90 MB) | Downloaded at run time | **Not committed**; download steps in README |
| Instagram, Facebook, LinkedIn, Google Business Profile | the platforms | handles and IDs in `config/accounts.json` |

## Not part of this engine
- Piyush's personal brand engine (Drive 1vZ68d7xaajdBLr0iBfrhGykVDhiyWJTF): it is the template's origin, not Arrow's. Not moved.
- Phase 1 and 2 design docs (Claude artifacts "architecture proposal" and "brand engine review"): decision history, linked from project memory, not code.
