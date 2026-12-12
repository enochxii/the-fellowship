import numpy as np, json, os, zipfile, colorsys
from PIL import Image, ImageDraw
OUT = '/workspace/work/sprites-blitz'
MAN = os.path.join(OUT, 'sprites.json')

def load_manifest():
    if os.path.exists(MAN):
        return json.load(open(MAN))
    return {"style": "SNES 16-bit pixel art (Breath of Fire / Chrono Trigger spirit)", "sprites": []}

def save_manifest(m):
    json.dump(m, open(MAN, 'w'), indent=1)

def add_entry(m, e):
    m['sprites'] = [s for s in m['sprites'] if s['name'] != e['name']] + [e]

def preview(img, path, s=4):
    img.resize((img.width * s, img.height * s), Image.NEAREST).save(path)

def rezip():
    z = os.path.join(OUT, 'sprites-blitz.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(OUT):
            rel = os.path.relpath(root, OUT).split(os.sep)[0]
            if rel in ('_src', 'v1', 'drop', 'ref'): continue
            for f in files:
                if f.endswith('.zip'): continue
                p = os.path.join(root, f)
                zf.write(p, os.path.relpath(p, OUT))
    return z

def clamp(v): return max(0, min(255, int(v)))
def shade(rgb, f, hue=0.0):
    r, g, b = [c / 255 for c in rgb]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    h = (h + hue) % 1.0
    l = max(0, min(1, l * f if f < 1 else l + (1 - l) * (f - 1)))
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return (clamp(r * 255), clamp(g * 255), clamp(b * 255))

def ramp(base):
    """4-shade ramp + outline: hi, base, shadow, dark, outline (hue-shifted shadows)"""
    return (shade(base, 1.28, -0.01), tuple(base), shade(base, 0.72, 0.02), shade(base, 0.5, 0.04), shade(base, 0.25, 0.05))

def at(m, dy, dx):
    k = 2
    p = np.pad(m, k)
    h, w = m.shape
    return p[k + dy:k + dy + h, k + dx:k + dx + w]

def dilate(m):
    return m | at(m, 1, 0) | at(m, -1, 0) | at(m, 0, 1) | at(m, 0, -1)

class Canvas:
    def __init__(s, w, h):
        s.w, s.h = w, h
        s.a = np.zeros((h, w, 4), np.uint8)
        s.dyes = {}
    def part(s, mask, rmp, behind=None, outline=True, flat=False, dye=None):
        if behind is not None: mask = mask & ~behind
        if not mask.any(): return
        hi, base, sh, dk, ol = rmp
        if outline:
            edge = dilate(mask) & ~mask
            if behind is not None: edge &= ~behind
            s.a[edge] = (*ol, 255)
        s.a[mask] = (*base, 255)
        if not flat:
            dk1 = mask & (~at(mask, 1, 0) | ~at(mask, 0, 1))
            sh1 = mask & ~dk1 & (~at(mask, 2, 0) | ~at(mask, 0, 2))
            hi1 = mask & ~dk1 & (~at(mask, -1, 0) | ~at(mask, 0, -1))
            s.a[sh1] = (*sh, 255); s.a[dk1] = (*dk, 255); s.a[hi1] = (*hi, 255)
        if dye:
            L = s.dyes.setdefault(dye, [])
            for c in rmp[:4]:
                if list(c) not in L: L.append(list(c))
    def px(s, x, y, rgb):
        if 0 <= x < s.w and 0 <= y < s.h: s.a[y, x] = (*rgb, 255)
    def img(s): return Image.fromarray(s.a, 'RGBA')

def _m(w, h): return Image.new('L', (w, h), 0)
def ell(b, W=48, H=64):
    i = _m(W, H); ImageDraw.Draw(i).ellipse([round(v) for v in b], fill=255); return np.array(i) > 0
def rect(b, W=48, H=64):
    i = _m(W, H); ImageDraw.Draw(i).rectangle([round(v) for v in b], fill=255); return np.array(i) > 0
def poly(pts, W=48, H=64):
    i = _m(W, H); ImageDraw.Draw(i).polygon([(round(x), round(y)) for x, y in pts], fill=255); return np.array(i) > 0
def line(a, b, w, W=48, H=64):
    i = _m(W, H); d = ImageDraw.Draw(i)
    a = (round(a[0]), round(a[1])); b = (round(b[0]), round(b[1]))
    d.line([a, b], fill=255, width=w)
    r = (w - 1) / 2
    for p in (a, b): d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=255)
    return np.array(i) > 0
