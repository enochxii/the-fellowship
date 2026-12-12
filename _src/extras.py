import sys, math; sys.path.insert(0, '/workspace/work/sprites-blitz/_src')
from monsters import *
XD = os.path.join(OUT, 'extras'); os.makedirs(XD, exist_ok=True)
def save(frames, name, cat, desc, fs=None):
    W, H = frames[0].size; sh = Image.new('RGBA', (W * len(frames), H))
    for i, f in enumerate(frames): sh.alpha_composite(f, (i * W, 0))
    fn = f'extras/{name}.png'; sh.save(os.path.join(OUT, fn)); preview(sh, os.path.join(XD, f'{name}_x4.png'))
    m = load_manifest(); e = {"name": name, "category": cat, "file": fn, "frame": [W, H], "frames": len(frames), "desc": desc}
    if fs: e['labels'] = fs
    add_entry(m, e); save_manifest(m)

def potion(col):
    m = Mk(16, 16); m.part(m.E((3, 5, 12, 14)), col); m.part(m.R((6, 2, 9, 5)), (200, 220, 230)); m.part(m.R((6, 1, 9, 1)), (140, 90, 50))
    m.px(5, 7, (255, 255, 255)); m.px(5, 8, (255, 255, 255)); return m.img()
def gem(col):
    m = Mk(16, 16); m.part(m.P([(8, 1), (14, 6), (8, 14), (2, 6)]), col)
    m.c.a[m.Ln((2, 6), (14, 6), 1) & m.P([(8, 1), (14, 6), (8, 14), (2, 6)])] = (*shade(col, 1.3), 255); m.px(6, 4, (255, 255, 255)); return m.img()
def eye_icon():
    m = Mk(16, 16); m.eye(8, 8, 6, (0, 0), iris=(220, 40, 120)); return m.img()
def sigil(col, n=5):
    m = Mk(16, 16); ring = m.E((1, 1, 14, 14)) & ~m.E((3, 3, 12, 12)); m.c.a[ring] = (*col, 255)
    pts = [(7.5 + math.cos(-math.pi / 2 + k * 2 * math.pi / n * 2) * 5, 7.5 + math.sin(-math.pi / 2 + k * 2 * math.pi / n * 2) * 5) for k in range(n)]
    for k in range(n): m.c.a[m.Ln(pts[k], pts[(k + 1) % n], 1)] = (*col, 255)
    e = dilate(m.c.a[..., 3] > 0) & ~(m.c.a[..., 3] > 0); m.c.a[e] = (*shade(col, 0.3), 255); return m.img()
def mushroom():
    m = Mk(16, 16); m.part(m.R((6, 8, 9, 14)), (240, 230, 210)); m.part(m.E((1, 2, 14, 11)) & m.R((0, 0, 15, 8)), (220, 50, 150))
    for x, y in [(4, 5), (8, 3), (11, 6)]: m.px(x, y, (255, 250, 200)); return m.img()
def coin():
    m = Mk(16, 16); m.part(m.E((2, 2, 13, 13)), GOLD_); m.c.a[m.R((7, 5, 8, 10))] = (150, 100, 30, 255); m.px(5, 5, (255, 255, 230)); return m.img()
def scroll():
    m = Mk(16, 16); m.part(m.R((3, 3, 12, 12)), (240, 220, 170)); m.part(m.R((2, 2, 13, 3)), (190, 140, 80)); m.part(m.R((2, 12, 13, 13)), (190, 140, 80))
    for y in (6, 8, 10): m.c.a[m.R((5, y, 10, y))] = (120, 60, 140, 255); return m.img()
def third_eye_key():
    m = Mk(16, 16); m.part(m.Ln((8, 8), (8, 15), 2), GOLD_); m.part(m.R((9, 12, 11, 13)), GOLD_); m.part(m.E((3, 1, 12, 9)), GOLD_)
    m.c.a[m.E((5, 3, 10, 7))] = (60, 220, 200, 255); m.px(7, 5, (10, 10, 20)); return m.img()
GOLD_ = (222, 176, 60)
ICONS = [('potion_red', potion((210, 40, 60))), ('potion_blue', potion((50, 110, 220))), ('potion_green', potion((60, 190, 90))), ('potion_psychic', potion((190, 70, 220))),
         ('gem_ruby', gem((210, 30, 70))), ('gem_sapphire', gem((40, 90, 220))), ('gem_emerald', gem((40, 180, 100))), ('gem_amethyst', gem((150, 60, 210))),
         ('eye_orb', eye_icon()), ('sigil_pentagram', sigil((120, 255, 200))), ('sigil_heptagram', sigil((255, 200, 90), 7)), ('spore_cap', mushroom()),
         ('coin', coin()), ('scroll', scroll()), ('third_eye_key', third_eye_key())]

def tile(kind, f=0):
    m = Mk(16, 16); a = m.c.a; ys, xs = np.mgrid[0:16, 0:16]
    if kind == 'psy_grass':
        t = (np.sin((xs + ys) * 0.8 + f) + 1) / 2
        cols = [(40, 120, 90), (90, 60, 160), (220, 80, 170), (255, 200, 110)]
    elif kind == 'swirl_floor':
        t = (np.sin(np.hypot(xs - 7.5, ys - 7.5) * 1.1 - np.arctan2(ys - 7.5, xs - 7.5) * 2 + f) + 1) / 2
        cols = [(30, 10, 60), (110, 30, 140), (230, 90, 150), (255, 220, 120)]
    elif kind == 'void_water':
        t = (np.sin(xs * 0.9 + f) * 0.5 + np.sin(ys * 0.7 + xs * 0.3) * 0.5 + 1) / 2
        cols = [(6, 6, 30), (20, 30, 90), (40, 110, 180), (140, 240, 240)]
    elif kind == 'eye_moss':
        t = ((xs * 7 + ys * 13) % 16) / 16.0; cols = [(30, 60, 40), (50, 100, 60), (80, 140, 70), (120, 180, 90)]
    else:  # crystal
        t = ((np.abs(xs - 8) + ys) % 8) / 8.0; cols = [(60, 30, 110), (120, 70, 200), (180, 140, 255), (240, 230, 255)]
    tt = t * (len(cols) - 1); i = np.floor(tt).astype(int); fr = tt - i
    idx = np.where(fr > BAYER[ys % 4, xs % 4], np.minimum(i + 1, 3), i)
    for k, c in enumerate(cols): a[idx == k] = (*c, 255)
    if kind == 'eye_moss':
        for (x, y) in [(4, 4), (11, 10)]:
            a[y, x - 1:x + 2] = (240, 240, 230, 255); a[y, x] = (200, 30, 80, 255)
    return m.img()
TILES = ['psy_grass', 'swirl_floor', 'void_water', 'eye_moss', 'crystal']

def fx_glow(f):
    m = Mk(32, 32); r = 6 + [0, 2, 4, 2][f]
    m.grad(m.E((16 - r, 16 - r, 16 + r, 16 + r)), [(255, 255, 230), (255, 220, 120), (240, 120, 200), (120, 60, 200)], 'r', outline=False)
    return m.img()
def fx_portal(f):
    m = Mk(48, 48)
    m.grad(m.E((4, 2, 44, 46)), [(255, 255, 255), (200, 120, 255), (110, 40, 200), (40, 10, 90), (10, 0, 30)][::-1] if False else [(10, 0, 30), (40, 10, 90), (110, 40, 200), (200, 120, 255)], 'r')
    for k in range(6):
        a0 = f * 0.5 + k * 1.047
        pts = [(24 + math.cos(a0 + j * 0.4) * (4 + j * 3), 24 + math.sin(a0 + j * 0.4) * (4 + j * 3.3)) for j in range(6)]
        for j in range(5): m.c.a[m.Ln(pts[j], pts[j + 1], 1)] = (*[(255, 230, 255), (150, 255, 230)][k % 2], 255)
    m.c.a[m.E((21, 21, 27, 27))] = (255, 255, 255, 255); return m.img()
def fx_burst(f):
    m = Mk(32, 32); r = [3, 7, 11, 14][f]; col = [(255, 255, 255), (255, 240, 140), (255, 150, 220), (150, 120, 255)][f]
    for k in range(8):
        a = k * math.pi / 4 + f * 0.2; m.c.a[m.Ln((16 + math.cos(a) * r * 0.4, 16 + math.sin(a) * r * 0.4), (16 + math.cos(a) * r, 16 + math.sin(a) * r), 2 if f < 3 else 1)] = (*col, 255)
    if f < 2: m.c.a[m.E((16 - r // 2, 16 - r // 2, 16 + r // 2, 16 + r // 2))] = (255, 255, 230, 255)
    else: m.c.a[m.E((16 - r, 16 - r, 16 + r, 16 + r)) & ~m.E((17 - r, 17 - r, 15 + r, 15 + r))] = (*col, 255)
    return m.img()

if __name__ == '__main__':
    save([i for _, i in ICONS], 'icons_16', 'items', '16x16 item and icon set', [n for n, _ in ICONS])
    save([tile(t) for t in TILES], 'tiles_psychedelic_16', 'tiles', '16x16 seamless-ish psychedelic terrain tiles', TILES)
    for t in ('psy_grass', 'swirl_floor', 'void_water'):
        save([tile(t, f * 1.57) for f in range(4)], f'tile_anim_{t}', 'tiles', f'4-frame animated {t} tile')
    save([fx_glow(f) for f in range(4)], 'fx_glow', 'fx', 'pulsing glow 32x32')
    save([fx_portal(f) for f in range(4)], 'fx_portal', 'fx', 'swirling portal 48x48')
    save([fx_burst(f) for f in range(4)], 'fx_spell_burst', 'fx', 'spell burst 32x32, play once')
    print('ok')
