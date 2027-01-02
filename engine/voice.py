"""Voiceover with Chatterbox (free, CPU). Usage: voice.py lines.json outdir
lines.json = [["n"|"s", "text"], ...]  n = narrator, s = mascot. Writes outdir/l<i>.wav and outdir/lines.json."""
import json, os, subprocess, sys
import torchaudio as ta
from chatterbox.tts import ChatterboxTTS
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import BRAND

TRIM = 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse'


def main(jobs):
    """jobs = [(lines, outdir)]; the model is loaded once."""
    model = ChatterboxTTS.from_pretrained(device='cpu')
    V = BRAND['voice']
    for lines, out in jobs:
        os.makedirs(out, exist_ok=True)
        done = []
        for i, (who, text) in enumerate(lines):
            c = V['mascot' if who == 's' else 'narrator']
            wav = model.generate(text, exaggeration=c['exaggeration'], cfg_weight=c['cfg'])
            raw, dst = os.path.join(out, f'raw{i}.wav'), os.path.join(out, f'l{i}.wav')
            ta.save(raw, wav, model.sr)
            af = (f"rubberband=pitch={c['pitch']}:tempo=1.0," if 'pitch' in c else '') + TRIM + ',loudnorm=I=-14'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', af, '-ar', '44100', dst], check=True)
            os.remove(raw)
            d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', dst],
                                     capture_output=True, text=True).stdout)
            done.append({'who': who, 'text': text, 'dur': round(d, 2)})
        json.dump(done, open(os.path.join(out, 'lines.json'), 'w'), indent=1)


if __name__ == '__main__':
    main([(json.load(open(a)), b) for a, b in zip(sys.argv[1::2], sys.argv[2::2])])
