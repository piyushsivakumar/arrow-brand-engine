# Job: WEEKLY (produce and schedule next week)

Read `rules.md` and this file. Settings: `config/settings.json`, slots: `config/plan.json`.

1. Check `Config!PAUSE_ALL` in the Content Calendar. If TRUE, stop and say so.
2. `bash engine/setup.sh`
3. Read the Drive sources in `config/accounts.json`, `config/learnings.md`, and the last two files in `config/weeks/` (don't repeat a topic or story).
4. Research. Every fact used in a post needs a page you opened; put its link in the item's `sources` and set `factual`.
5. If `config/weeks/<next Monday>.json` already exists, don't rewrite it: if its manifest shows every item sent in the current mode, just report; otherwise go to step 6. Else write `config/weeks/<next Monday>.json`, same shape as the latest one: R1 to R3, C1, S1 to S5, L1 to L3, G1, F1.
   - Reels: 7 to 9 lines, one card per line, setup, stakes, twist, payoff. `n` = narrator, `s` = mascot (with a `sparky` card and a stamp).
   - Each week: at least one comedy reel from `config/bank.json` (Friday slot), and one "rates the mess" reel using real photos.
   - Photo cards: `{"type":"photo","photo":<name in config/photos.json>}` with optional `kick`, `timer`, `rating`, `steps`, `face`, `gag`, `zoom`, `pos`. Mix mild to awful; use `gag` with `face: gross` once, on the worst. Add new photos to `config/photos.json` only from Pexels or Unsplash, look at each one, no people, and always label them stock, never as our jobs.
   - LinkedIn captions: the first line carries the post. Write it first: under 60 characters, one idea, a surprise, risk or sharp opinion the reader has to finish. Then a blank line, short lines, a numbered takeaway and one question at the end. Never open with a greeting, a label ("A safety reminder") or a question to a group. Everything in the hook must be true and sourced.
   - Comedy stays clean enough for a property manager to see. The cleaning steps must be real.
   - Rotate series. Made-up stories set `dramatized` and say so in the caption. Never invented reviews, numbers or client names.
6. `TTS_VENV=$HOME/cbx python3 engine/build_week.py config/weeks/<monday>.json --mode <mode from settings.json>`
   Run it in the background and wait; it takes about 15 to 25 minutes. Re-running is safe.
7. Look at the stills and one frame of each reel. Fix anything cut off or unclear, delete that item's Buffer post, and rebuild it.
8. Items held by a gate: rewrite once and rebuild with `--only KEY`. Still held: leave it out and say why.
9. Copy `out/<monday>/manifest.json` to `config/weeks/<monday>.manifest.json`; commit and push it with the week spec. Run log row in the sheet.
10. Post the digest to the owner: what posts when, attached `out/<monday>/digest.md` and reel files (copy them to the project files), and the Facebook group text in full so it can be pasted.
    The owner does not need to approve it: in live mode posts go out as scheduled, and he replies only to change something.
    In draft mode say plainly that nothing will publish.
