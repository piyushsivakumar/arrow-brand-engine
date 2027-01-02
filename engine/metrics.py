"""Weekly results: one CSV row per post sent in the last 7 days, with Buffer's metrics."""
import datetime as dt, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import buffer

now = dt.datetime.now(dt.timezone.utc)
iso = lambda d: d.strftime('%Y-%m-%dT%H:%M:%SZ')
names = {v: k for k, v in buffer.CH.items() if k != 'organization'}
rows = [{'due': p['dueAt'], 'platform': names.get(p['channelId'], p['channelId']), 'text': p['text'][:80], 'link': p.get('externalLink'),
         'metrics': {m['name']: m['value'] for m in p.get('metrics') or []}}
        for p in buffer.posts(['sent'], after=iso(now - dt.timedelta(days=8)), before=iso(now))]
print(json.dumps(rows, indent=1))
