"""Animated star mascot (inline SVG). Colours come from the brand config."""
from brand import BRAND
P = BRAND["palette"]
NAVY, NAVY2, TEAL, TEAL2, SUN, RED = P["navy"], P["navy2"], P["teal"], P["teal2"], P["sun"], P["red"]

def sparky(pid, props=True):
    star = "M200 8 C214 150 250 186 392 200 C250 214 214 250 200 412 C186 250 150 214 8 200 C150 186 186 150 200 8 Z"
    inner = "M200 70 C210 165 235 190 330 200 C235 210 210 235 200 340 C190 235 165 210 70 200 C165 190 190 165 200 70 Z"
    eye = lambda cx: f'<ellipse cx="{cx}" cy="190" rx="20" ry="27" fill="{NAVY}"/><circle cx="{cx+7}" cy="180" r="7" fill="#fff"/>'
    ex = {
        'neutral': eye(170) + eye(230) + f'<path d="M160 152 L184 148 M216 148 L240 152" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/><path d="M178 238 Q200 258 222 238" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>',
        'rage': f'<path d="M150 158 L190 176 M250 158 L210 176" stroke="{NAVY}" stroke-width="10" stroke-linecap="round"/><ellipse cx="172" cy="198" rx="16" ry="12" fill="{NAVY}"/><ellipse cx="228" cy="198" rx="16" ry="12" fill="{NAVY}"/><path d="M174 248 L186 238 L200 248 L214 238 L226 248" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linejoin="round" stroke-linecap="round"/>',
        'focus': f'<path d="M152 170 L190 178 M248 170 L210 178" stroke="{NAVY}" stroke-width="9" stroke-linecap="round"/>' + eye(172) + eye(228) + f'<path d="M184 244 L216 244" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/><path d="M216 244 Q228 262 236 246" fill="#ff8a8a"/>',
        'wink': eye(170) + f'<path d="M212 192 Q230 176 248 192" stroke="{NAVY}" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M172 232 Q200 262 228 232" stroke="{NAVY}" stroke-width="9" fill="none" stroke-linecap="round"/><ellipse cx="146" cy="226" rx="14" ry="8" fill="#ff8a5c" opacity=".7"/><ellipse cx="254" cy="226" rx="14" ry="8" fill="#ff8a5c" opacity=".7"/>',
        'gross': f'<path d="M100 200 Q150 120 200 150 Q250 120 300 200 Q250 290 200 300 Q150 290 100 200 Z" fill="#8bc34a" opacity=".75"/><path d="M152 180 L188 196 L152 208 M248 180 L212 196 L248 208" stroke="{NAVY}" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M166 240 Q183 226 200 240 Q217 254 234 240" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M196 243 Q198 284 214 282 Q230 278 224 246 Z" fill="#ff6b7d" stroke="{NAVY}" stroke-width="5"/>',
        'proud': f'<path d="M152 196 Q170 174 188 196 M212 196 Q230 174 248 196" stroke="{NAVY}" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M172 232 Q200 268 228 232 Z" fill="{NAVY}"/><ellipse cx="146" cy="226" rx="14" ry="8" fill="#ff8a5c" opacity=".7"/><ellipse cx="254" cy="226" rx="14" ry="8" fill="#ff8a5c" opacity=".7"/>',
    }
    faces = ''.join(f'<g id="{pid}-{k}" style="opacity:{1 if k=="neutral" else 0}">{v}</g>' for k, v in ex.items())

    def glove(flip):
        s = -1 if flip else 1
        return (f'<g transform="scale({s} 1)"><rect x="-26" y="34" width="52" height="16" rx="6" fill="#fff"/>'
                f'<ellipse cx="0" cy="8" rx="30" ry="33" fill="{TEAL}"/><ellipse cx="26" cy="-2" rx="10" ry="17" fill="{TEAL}" transform="rotate(30 26 -2)"/>'
                f'<path d="M-12 -14 L-12 -30 M0 -16 L0 -34 M12 -14 L12 -30" stroke="{TEAL}" stroke-width="14" stroke-linecap="round"/></g>')
    broom = (f'<rect x="-7" y="-210" width="14" height="300" rx="7" fill="#b07a45"/>'
             f'<path d="M-46 150 L-24 80 L24 80 L46 150 Z" fill="{SUN}" stroke="#c98a00" stroke-width="5"/>'
             f'<rect x="-28" y="72" width="56" height="18" rx="6" fill="{NAVY2}"/>'
             f'<path d="M-30 148 L-30 120 M-15 148 L-12 115 M0 148 L0 112 M15 148 L12 115 M30 148 L30 120" stroke="#c98a00" stroke-width="4"/>') if props else ''
    mop = (f'<rect x="-7" y="-210" width="14" height="300" rx="7" fill="#b07a45"/>'
           f'<rect x="-34" y="80" width="68" height="20" rx="8" fill="{TEAL2}"/>'
           + ''.join(f'<path d="M{x} 98 Q{x+6} 125 {x-2} 150" stroke="#fff" stroke-width="11" fill="none" stroke-linecap="round"/>' for x in (-28, -14, 0, 14, 28))) if props else ''
    # arms: shoulder -> glove, glove holds prop (prop drawn first so glove overlaps)
    armR = (f'<g id="{pid}-armR"><path d="M300 225 Q360 250 372 300" stroke="#e8a200" stroke-width="22" fill="none" stroke-linecap="round"/>'
            f'<g transform="translate(372 300)"><g id="{pid}-broom">{broom}</g>{glove(True)}</g></g>')
    armL = (f'<g id="{pid}-armL"><path d="M100 225 Q40 250 28 300" stroke="#e8a200" stroke-width="22" fill="none" stroke-linecap="round"/>'
            f'<g transform="translate(28 300)"><g id="{pid}-mop">{mop}</g>{glove(False)}</g></g>')
    return (f'<svg id="{pid}" viewBox="-70 -40 540 560" xmlns="http://www.w3.org/2000/svg" style="overflow:visible">'
            f'{armL}{armR}'
            f'<path d="{star}" fill="{SUN}" stroke="#e8a200" stroke-width="6"/><path id="{pid}-tint" d="{star}" fill="{RED}" style="opacity:0"/><path d="{inner}" fill="#ffd25e" opacity=".6"/>'
            f'{faces}</svg>')


FACES = ['neutral', 'rage', 'focus', 'wink', 'proud', 'gross']
def setface(pid, face, t):
    return ''.join(f'tl.set("#{pid}-{k}",{{opacity:{1 if k==face else 0}}},{t:.2f});' for k in FACES)


