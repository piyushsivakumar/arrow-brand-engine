"""Daily check: prints failed posts and empty upcoming days. Exit code 1 if something needs a person."""
import datetime as dt, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import buffer

now = dt.datetime.now(dt.timezone.utc)
iso = lambda d: d.strftime('%Y-%m-%dT%H:%M:%SZ')
bad = [p for p in buffer.posts(['error'], after=iso(now - dt.timedelta(days=2)), before=iso(now + dt.timedelta(days=1)))]
for p in bad:
    print('FAILED', p['id'], p['dueAt'], (p.get('error') or {}).get('message'), p['text'][:60])
upcoming = buffer.posts(['scheduled'], after=iso(now), before=iso(now + dt.timedelta(days=3)))
print('scheduled in next 3 days:', len(upcoming))
if not upcoming:
    print('WARNING: nothing scheduled in the next 3 days')
sys.exit(1 if bad or not upcoming else 0)
