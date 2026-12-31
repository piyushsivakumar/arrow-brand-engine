"""Still images in the brand look: carousels, stories, LinkedIn PDF, Google post graphic.

slides = [{"kind": "title"|"point"|"cta", "kicker": "", "title": "", "body": "", "items": []}]
"""
from PIL import Image, ImageDraw, ImageFont
from brand import BRAND

P = BRAND['palette']


def font(size, weight=800):
    f = ImageFont.truetype(BRAND['font_path'], size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def wrap(d, text, f, maxw):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return [l for l in lines + [cur] if l]


def _layout(d, s, W, scale, maxw):
    """Returns [(kind, text, font, height)] for the text stack."""
    out = []
    def add(text, size, weight, kind, lh=1.18, gap=0):
        f = font(int(size * scale), weight)
        for ln in wrap(d, text, f, maxw):
            out.append((kind, ln, f, int(f.size * lh)))
        out.append(('gap', '', f, int(gap * scale)))
    if s.get('kicker'):
        add(s['kicker'].upper(), 34, 800, 'kicker', gap=24)
    add(s['title'], 82 if s.get('kind') != 'point' else 68, 800, 'title', gap=36)
    if s.get('body'):
        add(s['body'], 40, 500, 'body', lh=1.4, gap=30)
    for it in s.get('items', []):
        f = font(int(40 * scale), 600)
        lines = wrap(d, it, f, maxw - int(70 * scale))
        for i, ln in enumerate(lines):
            out.append(('item' if i == 0 else 'itemc', ln, f, int(f.size * 1.3)))
        out.append(('gap', '', f, int(20 * scale)))
    return out


def card(s, size, page=None):
    W, H = size
    dark = s.get('kind') in ('title', 'cta')
    if dark:
        grad = Image.linear_gradient('L').resize((W, H))
        im = Image.composite(Image.new('RGB', size, P['navy']), Image.new('RGB', size, P['teal2']), grad).convert('RGBA')
        fg, sub, accent = '#ffffff', P['mint'], P['sun']
    else:
        im = Image.new('RGBA', size, P['sky'])
        fg, sub, accent = P['navy'], '#33475f', P['teal2']
    d = ImageDraw.Draw(im)
    pad = int(W * 0.085)
    logo = Image.open(BRAND['logo_path']).convert('RGBA')
    logo.thumbnail((int(W * 0.11), int(W * 0.11)))
    im.alpha_composite(logo, (pad, pad))
    d.text((pad + logo.width + 24, pad + logo.height // 2), BRAND['name'], font=font(int(W * 0.03), 700), fill=fg, anchor='lm')
    maxw = W - 2 * pad
    avail = H - pad * 2 - logo.height - int(W * 0.14)
    scale = W / 1080 * (1.35 if H / W > 1.5 else 1)
    stack = _layout(d, s, W, scale, maxw)
    while sum(x[3] for x in stack) > avail and scale > 0.45:
        scale *= 0.93
        stack = _layout(d, s, W, scale, maxw)
    y = pad + logo.height + max(int(W * 0.04), (avail - sum(x[3] for x in stack)) // 2)
    for kind, text, f, h in stack:
        if kind == 'kicker':
            d.text((pad, y), text, font=f, fill=accent)
        elif kind == 'title':
            d.text((pad, y), text, font=f, fill=fg)
        elif kind == 'body':
            d.text((pad, y), text, font=f, fill=sub)
        elif kind in ('item', 'itemc'):
            x = pad + int(70 * scale)
            if kind == 'item':
                r = int(f.size * 0.55)
                cy = y + int(f.size * 0.62)
                d.ellipse((pad, cy - r, pad + 2 * r, cy + r), fill=P['teal'])
                d.line([(pad + r * 0.5, cy), (pad + r * 0.9, cy + r * 0.4), (pad + r * 1.55, cy - r * 0.4)], fill='#ffffff', width=max(3, r // 4))
            d.text((x, y), text, font=f, fill=fg)
        y += h
    d.text((pad, H - pad), BRAND['website'], font=font(int(W * 0.028), 700), fill=accent, anchor='ls')
    if page:
        d.text((W - pad, H - pad), page, font=font(int(W * 0.028), 600), fill=sub, anchor='rs')
    return im.convert('RGB')


def carousel(slides, paths, size=(1080, 1350)):
    for i, (s, p) in enumerate(zip(slides, paths)):
        card(s, size, f'{i + 1}/{len(slides)}').save(p, quality=92)


def pdf(slides, path, size=(1080, 1350)):
    pages = [card(s, size, f'{i + 1}/{len(slides)}') for i, s in enumerate(slides)]
    pages[0].save(path, save_all=True, append_images=pages[1:], resolution=150)


def story(slide, path):
    card(slide, (1080, 1920)).save(path, quality=92)


def google(slide, path):
    card(dict(slide, kind=slide.get('kind', 'title')), (1200, 900)).save(path, quality=92)
