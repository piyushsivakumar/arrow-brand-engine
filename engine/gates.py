"""Quality gates. Returns a list of problems; an empty list means the item may be scheduled."""
import json, os, re, subprocess
from brand import CONFIG_DIR

G = json.load(open(os.path.join(CONFIG_DIR, 'gates.json')))


def _strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for k, v in x.items():
            if k not in ('sources', 'source'):
                yield from _strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from _strings(v)


def text(item, platform):
    bad = []
    blob = ' '.join(_strings(item)).lower()
    bad += [f'banned phrase "{w}"' for w in G['banned'] if re.search(r'(?<![a-z])' + re.escape(w), blob)]
    if len(item.get('text', '')) > G['limits'].get(platform, 10 ** 9):
        bad.append('post text too long')
    if item.get('factual') and not item.get('sources'):
        bad.append('factual claim without a source link')
    if item.get('dramatized') and not re.search(r'dramati|composite|story', (item.get('text', '') + item.get('source', '')).lower()):
        bad.append('dramatized story is not labelled')
    return bad


def video(path):
    r = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height:format=duration', '-of', 'json', path],
                                  capture_output=True, text=True, check=True).stdout)
    bad = []
    v = [s for s in r['streams'] if s['codec_type'] == 'video']
    if not v or (v[0]['width'], v[0]['height']) != (1080, 1920):
        bad.append('video is not 1080x1920')
    if not any(s['codec_type'] == 'audio' for s in r['streams']):
        bad.append('no audio')
    lo, hi = G['reel_seconds']
    if not lo <= float(r['format']['duration']) <= hi:
        bad.append('video length out of range')
    vol = subprocess.run(['ffmpeg', '-i', path, '-af', 'volumedetect', '-vn', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = re.search(r'mean_volume: (-?[\d.]+)', vol)
    if m and float(m.group(1)) < -35:
        bad.append('audio is nearly silent')
    return bad
