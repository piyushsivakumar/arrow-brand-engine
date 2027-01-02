# Job: HEALTH (daily)

Check `Config!PAUSE_ALL`; stop if TRUE. Run `python3 engine/health.py`.
- Exit 0: end without messaging anyone.
- A failed post: recreate it once, 2 hours ahead, from the week's `out/` files or by rebuilding with `--only KEY`. Still failing: tell the owner in two lines.
- Empty queue warning (Monday to Thursday only): the Sunday build did not run. Follow `weekly.md` now for this week's Monday; slots already past are skipped. Then tell the owner in two lines.
In draft mode (`config/settings.json`) an empty schedule is expected: stay silent about it.
