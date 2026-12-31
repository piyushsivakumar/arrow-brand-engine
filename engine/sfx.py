"""Synthesised sound effects, so no audio files live in git and nothing is licensed."""
import os, subprocess

SFX = {
    'gag': "0.6*sin(2*PI*(230*t-150*t*t)+4*sin(2*PI*13*t))*exp(-3*t)",
    'buzz': "0.25*(gt(sin(2*PI*110*t),0)-0.5)*lt(t,0.4)",
    'pop': "0.6*sin(2*PI*(500+900*t)*t)*exp(-28*t)",
    'whoosh': "0.35*(random(0)-0.5)*sin(PI*t/0.45)*2",
    'ding2': "0.3*(sin(2*PI*1046*t)+sin(2*PI*1568*t))*exp(-6*t)",
    'thud': "0.9*sin(2*PI*(90-60*t)*t)*exp(-12*t)",
    'stamp': "(0.7*sin(2*PI*120*t)+0.5*(random(1)-0.5))*exp(-22*t)",
}


def write(folder):
    os.makedirs(folder, exist_ok=True)
    for name, expr in SFX.items():
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f"aevalsrc='{expr.replace(',', chr(92) + ',')}':d=0.6:s=44100",
                        os.path.join(folder, name + '.wav')], check=True)
