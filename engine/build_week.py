"""Builds one week from a spec file: render, quality-check, then send to Buffer.

Usage: python3 engine/build_week.py config/weeks/<monday>.json --mode none|draft|live [--only R1,C1] [--out DIR] [--reuse]
  none  render and check only      draft  save to Buffer as drafts (nothing publishes)      live  schedule
Writes <out>/manifest.json and <out>/digest.md. Re-running skips items already sent in the same mode; a new mode replaces the earlier copy.
Copy <out>/manifest.json to config/weeks/<monday>.manifest.json and commit it, so a later run on a fresh machine knows the post ids.
"""
import argparse, datetime as dt, json, os, shutil, subprocess, sys, urllib.request
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from brand import BRAND, CONFIG_DIR
import gates, graphics, reel as reel_mod, sfx

PLAN = json.load(open(os.path.join(CONFIG_DIR, 'plan.json')))
TTS_PY = os.path.join(os.environ.get('TTS_VENV', os.path.expanduser('~/cbx')), 'bin', 'python')


def due(monday, key):
    day, hhmm = PLAN['slots'][key][:2]
    d = dt.date.fromisoformat(monday) + dt.timedelta(days=day)
    local = dt.datetime.combine(d, dt.time.fromisoformat(hhmm), ZoneInfo(PLAN['timezone']))
    return local.astimezone(dt.timezone.utc)


def voice(reels, out):
    args = []
    for key, it in reels:
        folder = os.path.join(out, key)
        assets = os.path.join(folder, 'assets')
        if os.path.exists(os.path.join(assets, 'lines.json')):
            old = json.load(open(os.path.join(assets, 'lines.json')))
            if [[l['who'], l['text']] for l in old] == it['lines']:
                continue
        os.makedirs(assets, exist_ok=True)
        json.dump(it['lines'], open(os.path.join(folder, 'script.json'), 'w'))
        args += [os.path.join(folder, 'script.json'), assets]
    if args:
        subprocess.run([TTS_PY, os.path.join(HERE, 'voice.py'), *args], check=True)


def fetch_photos(it, assets):
    """Photo cards name a photo in config/photos.json; it is downloaded, never committed."""
    lib = json.load(open(os.path.join(CONFIG_DIR, 'photos.json')))['photos']
    for c in it['cards']:
        if c['type'] == 'photo':
            c['file'] = c['photo'] + '.jpg'
            dst = os.path.join(assets, c['file'])
            if not os.path.exists(dst):
                req = urllib.request.Request(lib[c['photo']]['url'], headers={'User-Agent': 'brand-engine/1.0'})
                open(dst, 'wb').write(urllib.request.urlopen(req, timeout=60).read())


def render_reel(key, it, out):
    folder = os.path.join(out, key)
    assets = os.path.join(folder, 'assets')
    sfx.write(assets)
    shutil.copy(BRAND['font_path'], os.path.join(assets, 'font.ttf'))
    shutil.copy(BRAND['logo_path'], os.path.join(assets, 'logo.png'))
    lines = json.load(open(os.path.join(assets, 'lines.json')))
    if len(it['cards']) != len(lines):
        raise ValueError(f'{key}: {len(it["cards"])} cards for {len(lines)} lines')
    fetch_photos(it, assets)
    reel_mod.build(it, lines, folder)
    mp4 = os.path.join(out, key + '.mp4')
    subprocess.run(['npx', '-y', 'hyperframes@0.10.46', 'render', '-o', mp4], cwd=folder, check=True, timeout=1500)
    return mp4


def make(key, it, spec, out, made):
    """Returns (files, problems)."""
    _, _, platform, kind = PLAN['slots'][key]
    problems = gates.text(it, platform)
    files = []
    if kind == 'reel':
        files = [render_reel(key, it, out)]
        problems += gates.video(files[0])
    elif kind == 'carousel':
        files = [os.path.join(out, f'{key}-{i + 1}.jpg') for i in range(len(it['slides']))]
        graphics.carousel(it['slides'], files)
    elif kind == 'document':
        files = [os.path.join(out, key + '.pdf')]
        graphics.pdf(it['slides'], files[0])
    elif kind == 'story':
        if it.get('reel'):
            files = made.get(it['reel'], ([], []))[0]
            if not files:
                problems.append(f"reel {it['reel']} was not built")
        else:
            files = [os.path.join(out, key + '.jpg')]
            graphics.story(it['slide'], files[0])
    elif kind == 'video':
        files = made.get(it['reel'], ([], []))[0]
        if not files:
            problems.append(f"reel {it['reel']} was not built")
    elif platform == 'googlebusiness':
        files = [os.path.join(out, key + '.jpg')]
        graphics.google(it['slide'], files[0])
    return files, problems


def post_input(key, it, files, when, mode):
    import buffer
    _, _, platform, kind = PLAN['slots'][key]
    ids = [buffer.upload(f) for f in files]
    video = lambda i: {'video': {'id': i, 'metadata': {'thumbnailOffset': 1500}}}
    if kind in ('reel', 'video'):
        assets = [video(ids[0])]
    elif kind == 'story':
        assets = [video(ids[0]) if files[0].endswith('.mp4') else {'image': {'id': ids[0]}}]
    elif kind == 'document':
        assets = [{'document': {'id': ids[0], 'title': it['title']}}]
    else:
        assets = [{'image': {'id': i}} for i in ids]
    post = {'channelId': buffer.CH[platform], 'text': it.get('text', ''), 'mode': 'customScheduled',
            'dueAt': when.strftime('%Y-%m-%dT%H:%M:%S.000Z'), 'schedulingType': 'automatic'}
    if assets:
        post['assets'] = assets
    if mode == 'draft':
        post['saveToDraft'] = True
    if platform == 'instagram':
        post['metadata'] = {'instagram': {'type': {'reel': 'reel', 'story': 'story', 'carousel': 'post'}[kind],
                                          'shouldShareToFeed': kind != 'story', 'isAiGenerated': kind == 'reel'}}
    elif platform == 'googlebusiness':
        post['metadata'] = {'google': {'type': 'whats_new', 'detailsWhatsNew': {'button': 'learn_more', 'link': 'https://' + BRAND['website']}}}
    return post


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('spec')
    ap.add_argument('--mode', choices=['none', 'draft', 'live'], default='none')
    ap.add_argument('--only', default='')
    ap.add_argument('--out', default='')
    ap.add_argument('--reuse', action='store_true', help='send the files already built and approved instead of rendering again')
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    monday = spec['monday']
    out = os.path.abspath(a.out or os.path.join('out', monday))
    os.makedirs(out, exist_ok=True)
    mpath = os.path.join(out, 'manifest.json')
    kept = os.path.join(CONFIG_DIR, 'weeks', monday + '.manifest.json')
    src = mpath if os.path.exists(mpath) else kept
    manifest = json.load(open(src)) if os.path.exists(src) else {}
    items = spec['items']
    only = set(filter(None, a.only.split(',')))
    keys = [k for k in PLAN['slots'] if k in items and (not only or k in only)]
    voice([(k, items[k]) for k in keys if PLAN['slots'][k][3] == 'reel'], out)
    made = {}
    for k in sorted(keys, key=lambda k: PLAN['slots'][k][3] != 'reel'):
        it, platform = items[k], PLAN['slots'][k][2]
        rec = manifest.setdefault(k, {})
        if rec.get('mode') == a.mode and rec.get('id') and all(os.path.exists(f) for f in rec['files']):
            made[k] = (rec['files'], [])
            continue
        try:
            if a.reuse and rec.get('files') is not None and not rec.get('problems') and all(os.path.exists(f) for f in rec['files']):
                files, problems = rec['files'], gates.text(it, platform)
            else:
                files, problems = make(k, it, spec, out, made)
            made[k] = (files, problems)
            when = due(monday, k)
            rec.update(files=files, problems=problems, due=when.isoformat(), platform=platform)
            if not problems and a.mode != 'none' and platform != 'facebook_group':
                if when < dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=30):
                    rec['problems'] = ['slot has already passed']
                else:
                    import buffer
                    if rec.get('id'):  # replace the earlier draft or scheduled copy
                        buffer.delete(rec.pop('id'))
                    p = buffer.create(post_input(k, it, files, when, a.mode))
                    rec.update(id=p['id'], mode=a.mode, status=p['status'])
        except Exception as e:  # one bad item must not stop the week
            rec['problems'] = [f'{type(e).__name__}: {e}'[:400]]
        print(k, rec.get('status', 'built'), rec.get('problems') or '')
        json.dump(manifest, open(mpath, 'w'), indent=1)
    digest(spec, manifest, out, a.mode)


def digest(spec, manifest, out, mode):
    tz = ZoneInfo(PLAN['timezone'])
    lines = [f"# Week of {spec['monday']} ({ {'none': 'preview', 'draft': 'drafts, nothing will publish', 'live': 'scheduled'}[mode]})", '']
    for k in sorted(manifest, key=lambda k: manifest[k].get('due', '')):
        r, it = manifest[k], spec['items'].get(k, {})
        when = dt.datetime.fromisoformat(r['due']).astimezone(tz).strftime('%a %b %-d, %-I:%M %p') if r.get('due') else '?'
        lines += [f"## {k}: {when}, {r.get('platform', '')}" + (f" (HELD: {'; '.join(r['problems'])})" if r.get('problems') else ''), '',
                  it.get('text', '') or it.get('title', ''), '']
    open(os.path.join(out, 'digest.md'), 'w').write('\n'.join(lines))


if __name__ == '__main__':
    main()
