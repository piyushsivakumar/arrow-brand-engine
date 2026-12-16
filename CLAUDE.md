# Rules for working on this repo

## Layout
- `engine/` and `prompts/` must stay **generic**. No brand name, website, colours, handles, IDs or Arrow facts in them. Put those in `config/` and read them from there (`engine/brand.py` for code).
- `config/` holds everything Arrow-specific. `config/README.md` lists each file.
- `sheets/` holds layouts only: header row + 3 invented rows (year 2030, example.com). Never real data.

## Never commit
- API keys, tokens or `.env` (names go in `.env.example` only).
- Real lead, client or contact data, metrics rows or sheet exports.
- Rendered media (mp4, wav, large PDFs) or the Kokoro model files. `.gitignore` covers these; don't force-add.

## Source of truth
- The Drive folder "06 Social Engine" (IDs in `config/accounts.json`) is live. The `.md` / `.csv` copies in `config/` are snapshots. If they differ, Drive wins: update the snapshot, don't edit Drive to match the repo.
- Only Piyush changes the Brand Bible. Propose changes; don't make them.
- Don't write to the live sheet, Drive or Buffer while working on code unless the owner asks.

## Content rules the code must keep
- Posts only use the Brand Bible's **Approved Facts**. Never invented reviews, numbers or results. No faces. No copyrighted music.
- Every job checks `PAUSE_ALL` first and writes a Run log row.
- Publishing only through Buffer's API.

## Working
- Test a change with a quick preview before committing:
  `python3 engine/render.py config/specs/W01-R3.json /tmp/out --no-voice` and
  `python3 engine/carousel.py config/specs/W01-L1.json /tmp/out/x.pdf`.
- Small commits with clear names. Explain steps plainly: the owner is not a developer.
- All money in CAD unless a tool prices in USD (say so). Label claims FACT / ASSUMPTION / UNVERIFIED in research notes.
