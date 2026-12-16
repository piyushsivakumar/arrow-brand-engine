# arrow-brand-engine

The organic social media engine for **Arrow Janitor Service**: it plans, writes, renders, schedules and reviews short videos and LinkedIn carousels for Instagram, Facebook and LinkedIn, with the owner approving posts until each series earns auto-posting.

The code and job prompts are generic. Everything about Arrow (brand voice, approved facts, accounts, colours, schedule) is in [`config/`](config/README.md), so the rest can be compared with the template repo `piyushsivakumar/brand-engine`.

## How it works

```
Drive "06 Social Engine"            this repo                       outside
------------------------            ---------                       -------
Brand Bible        ─┐
Hook Library        ├─> prompts/producer.md ─> spec JSON ─> engine/render.py  ─> reel .mp4
Learnings           │        (Sunday)                   └─> engine/carousel.py ─> LinkedIn .pdf
Content Calendar  <─┘                │
   (Google Sheet)                    └─> owner approves in the sheet
        ^                                   │
        │                prompts/publisher.md (Monday) ──> Buffer API ──> IG / FB / LinkedIn
        └──────────────  prompts/analyst.md   (Monday) <── Buffer stats, lead tracker
```

Each weekly job reads only its prompt, `prompts/rules.md`, and the 4 Drive files, then writes to the sheet. Nothing depends on a long chat history. A full diagram is in `config/docs/flowchart.html`.

## Folders

| Folder | What's in it |
|---|---|
| `engine/` | Python renderer: reels (`render.py`), carousels (`carousel.py`), voice (`tts.py`), config loader (`brand.py`) |
| `prompts/` | Instructions for each scheduled job, plus shared rules and the quality gate |
| `sheets/` | Layout of every Content Calendar tab (headers + 3 invented rows) |
| `config/` | Everything Arrow-specific, including an [inventory](config/docs/inventory.md) of where each part lives |

## Run it

You need Python 3.10+ and ffmpeg.

```bash
pip install -r requirements.txt
cp .env.example .env          # then fill in the keys (never commit .env)
```

**Quick preview, no keys, no voice model** (brand-gradient background, silent):

```bash
python3 engine/render.py config/specs/W01-R3.json out/ --no-voice
python3 engine/carousel.py config/specs/W01-L1.json out/W01-L1.pdf
```

**Full reel with stock footage and voice:**

1. Download the two free Kokoro model files from the `model-files-v1.0` release of github.com/thewh1teagle/kokoro-onnx: `kokoro-v1.0.int8.onnx` and `voices-v1.0.bin`. Put them in `engine/models/` (git ignores this folder), or point `KOKORO_MODEL` / `KOKORO_VOICES` at them.
2. Set `PEXELS_API_KEY` (free at pexels.com/api). Without it you get the gradient preview.
3. `python3 engine/render.py config/specs/W01-R1.json out/`

Output: `<id>.mp4`, `<id>-cover.jpg` and `<id>-credits.json` (Pexels credits). `engine/used_clips.json` remembers which stock clips were used so they aren't repeated.

## Spec format

Reel (`config/specs/W01-R1.json` is a real example):

```json
{"id": "W01-R1", "series": "S3", "voice": "af_heart", "cta": "End card text",
 "beats": [{"text": "On-screen text", "vo": "Spoken line", "query": "pexels search", "n": 1, "min": 1.8}]}
```

Carousel: `{"id": "...", "slides": [{"kind": "title", "title": "...", "body": "..."}, {"n": 1, "title": "...", "body": "..."}, {"kind": "cta", "title": "...", "body": "...", "foot": "..."}]}`

## What it connects to

| Service | Used for | Secret |
|---|---|---|
| Google Drive + Sheets | The 4 source files and the Content Calendar (IDs in `config/accounts.json`) | Claude's Google connectors |
| Buffer (Arrow's own account) | Scheduling posts and reading stats | `BUFFER_ARROW_API_KEY` |
| Pexels | Free stock video | `PEXELS_API_KEY` |
| Kokoro ONNX | Free AI voice, runs locally | none (model files downloaded) |
| Lead tracker (sales engine) | Counting quote requests from social, read-only | Claude's Google connectors |

## Status (2026-12-16)

- Week 1 (3 reels + 1 carousel) rendered as previews and waiting for approval.
- The Sunday/Monday jobs in `config/schedule.json` are not scheduled yet.
- Publishing stays manual until each Buffer channel passes a dry run.
