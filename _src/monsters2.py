"""v2 chibi-cute monsters: 4 frames each (idle, move, attack, hurt)."""
import sys, math; sys.path.insert(0, '/workspace/work/sprites-blitz/_src')
from common import *
from chibi import cr
MD = os.path.join(OUT, 'monsters'); os.makedirs(MD, exist_ok=True)
K = (58, 36, 62); W = (255, 255, 255); CH = (255, 150, 168)

class C:
    def __init__(s, S): s.S = S; s.c = Canvas(S, S)
    def E(s, b): return ell(b, s.S, s.S)
    def R(s, b): return rect(b, s.S, s.S)
    def P(s, p): return poly(p, s.S, s.S)
    def L(s, a, b, w): return line(a, b, w, s.S, s.S)
    def part(s, m, col, **k): s.c.part(m, cr(col), **k)
    def px(s, x, y, col): s.c.px(int(round(x)), int(round(y)), col)
    def eye(s, x, y, w=3, h=4, iris=None, hurt=False, closed=False):
        x, y = int(round(x)), int(round(y))
        if hurt:  # > <
            for i in range(3): s.px(x + i, y + i, K); s.px(x + i, y + 2 * 2 - i, K)
            return
        if closed:
            for i in range(w + 1): s.px(x + i, y + 2 + (1 if i in (0, w) else 0) - 1, K)
            return
        for i in range(w):
            for j in range(h): s.px(x + i, y + j, K)
        if iris:
            for i in range(w): s.px(x + i, y + h - 1, iris)
            if h > 3: s.px(x + w // 2, y + h - 2, iris)
        s.px(x, y, W)
        if w >= 3: s.px(x + 1, y, W); s.px(x, y + 1, W)
        s.px(x + w - 1, y + h - 2, (230, 220, 255))
    def cheeks(s, x1, x2, y):
        for x in (x1, x2): s.px(x, y, CH); s.px(x + 1, y, CH)
    def smile(s, x, y, open_=False):
        s.px(x - 1, y, (176, 82, 98)); s.px(x + 1, y, (176, 82, 98)); s.px(x, y + 1, (176, 82, 98))
        if open_: s.px(x, y, (240, 120, 140))
    def sparkle(s, x, y, col=(255, 236, 130)):
        for dx, dy in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]: s.px(x + dx, y + dy, col)
        s.px(x, y, W)
    def img(s): return s.c.img()
    def flash(s):  # hurt tint: lighten every opaque pixel a little
        a = s.c.a; m = a[..., 3] > 0
        a[m, :3] = np.minimum(255, a[m, :3].astype(int) * 0.6 + 255 * 0.4).astype(np.uint8)

def cosmic_cat(f):
    m = C(48); b = [0, 1, -1, 2][f]; dx = [0, 1, 2, -1][f]
    tail = m.L((34 + dx, 40), (42 + dx, 30 - b), 4) | m.E((38 + dx, 24 - b, 45 + dx, 31 - b))
    m.part(tail, (110, 92, 210))
    body = m.E((12 + dx, 28 + b, 36 + dx, 45))
    head = m.E((9 + dx, 10 + b, 35 + dx, 33 + b))
    ears = m.P([(11 + dx, 18 + b), (12 + dx, 6 + b), (20 + dx, 13 + b)]) | m.P([(33 + dx, 18 + b), (32 + dx, 6 + b), (24 + dx, 13 + b)])
    m.part(body, (110, 92, 210)); m.part(ears | head, (124, 104, 226))
    for (x, y) in [(13, 9), (31, 9)]: m.px(x + dx, y + b + 2, (255, 170, 200))
    paws = m.E((14 + dx, 41, 21 + dx, 46)) | m.E((26 + dx, 41, 33 + dx, 46))
    if f == 2: paws = m.E((14 + dx, 41, 21 + dx, 46)) | m.E((33 + dx, 24, 41 + dx, 30))
    m.part(paws, (150, 132, 236))
    for (x, y) in [(15, 33), (27, 36), (20, 40), (17, 22), (30, 26), (40, 27)]: m.px(x + dx, y + b, (255, 250, 210))
    ey = 19 + b
    m.eye(14 + dx, ey, 4, 5, iris=(250, 210, 90), hurt=f == 3); m.eye(26 + dx, ey, 4, 5, iris=(250, 210, 90), hurt=f == 3)
    m.cheeks(12 + dx, 31 + dx, 25 + b); m.smile(22 + dx, 26 + b, f == 2)
    m.sparkle(30 + dx, 14 + b, (255, 140, 210))  # third-eye star
    if f == 2:
        for i in range(3): m.part(m.L((40 + i * 2, 16 + i * 3), (46, 22 + i * 3), 1), (255, 236, 130), outline=False)
    if f == 0: m.sparkle(4, 8); m.sparkle(42, 6)
    if f == 3: m.flash()
    return m.img()

def spore_spirit(f):
    m = C(48); b = [0, -2, 0, 2][f]; sq = [0, 1, -1, 2][f]
    feet = m.E((16, 42, 22, 46)) | m.E((26, 42, 32, 46))
    m.part(feet, (230, 210, 186))
    stem = m.E((14 - sq, 24 + b, 34 + sq, 45))
    m.part(stem, (252, 240, 220))
    cap = m.E((6 - sq, 6 + b + sq, 42 + sq, 32 + b)) & m.R((0, 0, 47, 24 + b))
    m.part(cap, (246, 130, 150))
    for (x, y, r) in [(14, 12, 3), (24, 9, 3), (34, 13, 3), (19, 19, 2), (30, 20, 2)]:
        m.part(m.E((x - r, y - r + b, x + r, y + r + b)), (255, 250, 240), outline=False)
    ey = 30 + b
    m.eye(18, ey, 3, 4, iris=(120, 90, 70), hurt=f == 3); m.eye(27, ey, 3, 4, iris=(120, 90, 70), hurt=f == 3)
    m.cheeks(15, 31, 35 + b); m.smile(24, 36 + b, f == 2)
    if f in (0, 2):
        for (x, y) in ([(5, 20), (42, 24), (8, 34)] if f == 0 else [(40, 28), (44, 22), (42, 34), (46, 30), (38, 36)]):
            m.part(m.E((x - 1, y - 1, x + 2, y + 2)), (240, 226, 170), outline=False)
    if f == 3: m.flash()
    return m.img()

def tentacle_seraph(f):
    m = C(48); b = [0, -1, -2, 1][f]
    for i in range(6):
        x0 = 12 + i * 4.8; ph = f * 1.2 + i
        pts = [(x0, 30 + b)] + [(x0 + math.sin(ph + j * 0.9) * 3 + (i - 2.5) * j * 0.8, 30 + b + j * 3.6) for j in range(1, 5)]
        for j in range(4): m.part(m.L(pts[j], pts[j + 1], max(2, 5 - j)), [(200, 170, 240), (240, 170, 220), (170, 200, 240)][i % 3])
    flap = [0, 3, 5, -2][f]
    for sx in (-1, 1):
        wing = m.P([(24 + sx * 12, 22 + b), (24 + sx * 23, 10 + b - flap), (24 + sx * 21, 18 + b - flap // 2), (24 + sx * 23, 22 + b), (24 + sx * 14, 28 + b)])
        m.part(wing, (250, 250, 255))
    head = m.E((10, 4 + b, 38, 33 + b))
    m.part(head, (206, 186, 246))
    for (x, y, col) in [(16, 10, (250, 200, 230)), (30, 12, (190, 230, 250)), (22, 7, (255, 255, 255))]: m.px(x, y + b, col); m.px(x + 1, y + b, col)
    ey = 18 + b
    m.eye(15, ey, 4, 5, iris=(140, 110, 220), hurt=f == 3); m.eye(28, ey, 4, 5, iris=(140, 110, 220), hurt=f == 3)
    m.cheeks(13, 33, 25 + b); m.smile(24, 26 + b, f == 2)
    if f == 2:
        for k in range(8):
            a = k * math.pi / 4; m.px(24 + math.cos(a) * 21, 18 + math.sin(a) * 15, (255, 236, 160))
    if f == 3: m.flash()
    return m.img()

def eye_cluster(f):
    m = C(48); b = [0, -1, 0, 1][f]
    blob = m.E((8, 10 + b, 40, 42 + b))
    m.part(blob, (236, 196, 236))
    eyes = [(24, 26, 7), (13, 19, 5), (35, 19, 5), (12, 33, 5), (36, 33, 5), (24, 13, 5), (24, 38, 4)]
    irs = [(150, 100, 220), (90, 180, 220), (240, 120, 160), (120, 200, 140), (250, 180, 90), (160, 120, 240), (90, 180, 220)]
    look = [(0, 0), (-1, 0), (1, 0), (0, 1)][f] if f < 3 else (0, 0)
    for (x, y, r), ir in zip(eyes, irs):
        y += b
        m.part(m.E((x - r, y - r, x + r, y + r)), (252, 250, 255))
        if f == 3: m.part(m.R((x - r + 2, y, x + r - 2, y)), (90, 60, 90), outline=False); continue
        ri = max(2, int(r * 0.6)); lx, ly = look
        m.part(m.E((x - ri + lx, y - ri + ly, x + ri + lx, y + ri + ly)), ir, outline=False)
        m.c.a[m.E((x - 1 + lx, y - 1 + ly, x + 1 + lx, y + 1 + ly))] = (*K, 255)
        m.px(x - ri + 1 + lx, y - ri + 1 + ly, W)
    if f == 2:
        m.part(m.R((30, 24 + b, 47, 28 + b)), (220, 170, 255), outline=False); m.part(m.R((30, 25 + b, 47, 27 + b)), (255, 240, 255), outline=False)
    for (x, y) in [(5, 8), (42, 40)]: m.sparkle(x, y)
    if f == 3: m.flash()
    return m.img()

def sigil_wraith(f):
    m = C(48); b = [0, -2, -1, 1][f]; sway = [0, 2, 0, -2][f]
    ghost = m.E((10, 6 + b, 38, 34 + b)) | m.P([(10, 22 + b), (38, 22 + b), (36 + sway, 38), (30 + sway, 44), (26 + sway, 38), (20 + sway, 44), (14 + sway, 38)])
    m.part(ghost, (196, 226, 252))
    arms = m.E((5, 24 + b, 13, 30 + b)) | m.E((35, 24 + b, 43, 30 + b))
    if f == 2: arms = m.E((5, 24 + b, 13, 30 + b)) | m.E((37, 16 + b, 45, 22 + b))
    m.part(arms, (196, 226, 252))
    ey = 16 + b
    m.eye(16, ey, 3, 5, iris=(120, 140, 230), hurt=f == 3); m.eye(28, ey, 3, 5, iris=(120, 140, 230), hurt=f == 3)
    m.cheeks(13, 32, 22 + b); m.smile(23, 23 + b, f == 2)
    for (x, y) in [(4, 10), (44, 12)]:
        m.part(m.E((x - 2, y - 3 + b, x + 2, y + 2 + b)), (150, 200, 255), outline=False); m.px(x, y + b, W)
    if f == 2:
        cx, cy, r = 40, 34, 7
        ring = m.E((cx - r, cy - r, cx + r, cy + r)) & ~m.E((cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1))
        m.c.a[ring] = (220, 140, 255, 255)
        pts = [(cx + math.cos(-math.pi / 2 + k * 4 * math.pi / 5) * 5, cy + math.sin(-math.pi / 2 + k * 4 * math.pi / 5) * 5) for k in range(5)]
        for k in range(5): m.c.a[m.L(pts[k], pts[(k + 1) % 5], 1)] = (240, 190, 255, 255)
    if f == 3: m.flash()
    return m.img()

def melting_idol(f):
    m = C(48); b = [0, 1, 0, 2][f]
    goo = m.E((6, 38, 42, 46))
    for i, x in enumerate([12, 18, 26, 33, 38]):
        L = 4 + (i * 5 + f * 3) % 7; goo |= m.L((x, 32), (x, 34 + L), 3)
    if f == 2: goo |= m.P([(40, 46), (47, 30), (47, 46)]) | m.E((36, 22, 47, 34))
    m.part(goo, (186, 120, 236))
    head = m.R((10, 10 + b, 38, 38)) | m.E((8, 6 + b, 40, 20 + b))
    m.part(head, (206, 196, 176) if f != 3 else (190, 180, 166))
    m.part(m.R((10, 12 + b, 38, 15 + b)), (246, 206, 104))
    crown = m.P([(12, 8 + b), (16, 1 + b), (20, 7 + b), (24, 0 + b), (28, 7 + b), (32, 1 + b), (36, 8 + b)])
    m.part(crown, (246, 206, 104))
    m.part(m.E((22, 2 + b, 26, 6 + b)), (120, 220, 240))
    ey = 20 + b
    m.eye(15, ey, 4, 4, iris=(120, 220, 240), hurt=f == 3, closed=f == 0); m.eye(29, ey, 4, 4, iris=(120, 220, 240), hurt=f == 3, closed=f == 0)
    m.cheeks(13, 33, 27 + b); m.smile(24, 29 + b, f == 2)
    if f == 3:
        m.c.a[m.L((30, 10 + b), (34, 18 + b), 1)] = (*K, 255); m.c.a[m.L((34, 18 + b), (31, 24 + b), 1)] = (*K, 255); m.flash()
    for (x, y) in [(13, 33), (33, 34)]: m.px(x, y, (230, 200, 250))
    return m.img()

def pyramid(f):
    m = C(64); b = [0, -2, -1, 1][f]
    halo = m.E((22, 1 + b, 42, 7 + b)) & ~m.E((24, 3 + b, 40, 6 + b))
    m.part(halo, (255, 230, 120), outline=False)
    legs = m.L((24, 50), (22, 58), 4) | m.L((40, 50), (42, 58), 4) | m.E((18, 56, 26, 61)) | m.E((38, 56, 46, 61))
    m.part(legs, (230, 170, 80))
    arms = m.L((16, 38 + b), (8, 32 + b), 3) | m.L((48, 38 + b), (56, 32 + b if f != 2 else 24), 3)
    m.part(arms, (230, 170, 80))
    pyr = m.P([(32, 8 + b), (56, 52 + b), (8, 52 + b)])
    m.part(pyr, (248, 206, 110))
    for y in (24, 36, 46): m.c.a[m.R((0, y + b, 63, y + b)) & pyr & ~at(pyr, 1, 0)] = (*shade((248, 206, 110), 0.8), 255)
    # big eye
    eye = m.E((22, 24 + b, 42, 38 + b))
    m.part(eye, (252, 250, 255))
    if f == 3:
        m.part(m.R((24, 31 + b, 40, 31 + b)), K, outline=False)
        m.c.a[m.L((40, 14 + b), (44, 30 + b), 1)] = (*K, 255); m.flash()
    else:
        lx = [0, -2, 0, 0][f]
        m.part(m.E((27 + lx, 26 + b, 37 + lx, 36 + b)), (90, 190, 220), outline=False)
        m.c.a[m.E((30 + lx, 29 + b, 34 + lx, 33 + b))] = (*K, 255)
        m.px(29 + lx, 28 + b, W); m.px(30 + lx, 28 + b, W)
    m.cheeks(18, 44, 42 + b); m.smile(32, 44 + b, f == 2)
    if f == 2:
        m.part(m.R((42, 30 + b, 63, 33 + b)), (255, 160, 170), outline=False); m.part(m.R((42, 31 + b, 63, 32 + b)), (255, 236, 240), outline=False)
    for (x, y) in [(6, 10), (56, 14)]: m.sparkle(x, y)
    return m.img()

def moon_god(f):
    m = C(64); b = [0, -2, 0, 1][f]
    moon = m.E((10, 10 + b, 50, 52 + b)) & ~m.E((24, 2 + b, 62, 44 + b))
    drips = np.zeros((64, 64), bool)
    for i, (x, y) in enumerate([(16, 46), (22, 50), (30, 51), (38, 48)]):
        L = 3 + (i * 3 + f * 2) % 6; drips |= m.L((x, y + b), (x, y + b + L), 3) | m.E((x - 2, y + b + L - 1, x + 2, y + b + L + 3))
    body = moon | drips
    ys, xs = np.nonzero(body)
    cols = [(250, 230, 250), (220, 236, 255), (236, 250, 220), (255, 236, 210)]
    m.part(body, (236, 232, 252))
    for y, x in zip(ys, xs):
        t = int((x + y + f * 3) / 6) % 4
        if (x + y) % 2 == 0 and m.c.a[y, x, :3].tolist() == list((236, 232, 252)): m.c.a[y, x] = (*cols[t], 255)
    # nightcap
    cap = m.P([(10, 18 + b), (30, 10 + b), (36, 2 + b), (40, 6 + b), (32, 14 + b), (22, 22 + b)])
    m.part(cap, (170, 140, 230)); m.part(m.E((37, 1 + b, 43, 7 + b)), (255, 250, 255))
    m.sparkle(24, 13 + b, (255, 230, 120))
    ey = 26 + b
    if f == 3: m.eye(16, ey, 3, 3, hurt=True)
    else: m.eye(15, ey, 4, 3, closed=f != 2, iris=(150, 120, 230))
    m.cheeks(13, 22, 33 + b); m.smile(19, 36 + b, f == 2)
    if f == 2:
        m.part(m.E((40, 24 + b, 54, 38 + b)), (255, 236, 140)); m.part(m.E((44, 28 + b, 50, 34 + b)), (255, 255, 230), outline=False)
        for i in range(3): m.c.a[m.L((54, 31 + b - 4 + i * 4), (62, 31 + b - 6 + i * 6), 1)] = (255, 236, 140, 255)
    for (x, y) in [(50, 10), (56, 50), (4, 40)]: m.sparkle(x, y)
    if f == 3: m.flash()
    return m.img()

MONSTERS = [('cosmic_cat', cosmic_cat, 'monster', 'Chibi starfield cat with a third-eye star; swipe attack'),
            ('spore_spirit', spore_spirit, 'monster', 'Pink-cap mushroom buddy puffing spores'),
            ('tentacle_seraph', tentacle_seraph, 'monster', 'Pastel winged octopus seraph with a halo burst'),
            ('eye_cluster', eye_cluster, 'monster', 'Lilac blob of glossy multicolor eyes; beam attack'),
            ('sigil_wraith', sigil_wraith, 'monster', 'Baby-blue ghost casting a pentagram sigil'),
            ('melting_idol', melting_idol, 'monster', 'Crowned stone idol oozing purple goo'),
            ('boss_all_seeing_pyramid', pyramid, 'boss', '64x64 boss: golden pyramid with one big eye, halo, tiny legs; beam attack'),
            ('boss_melting_moon_god', moon_god, 'boss', '64x64 boss: iridescent crescent moon in a nightcap, dripping; moon-orb attack')]
LABELS = ['idle', 'move', 'attack', 'hurt']
if __name__ == '__main__':
    for f in os.listdir(MD): os.remove(os.path.join(MD, f))
    man = load_manifest()
    man['sprites'] = [s for s in man['sprites'] if s['category'] not in ('monster', 'boss')]
    save_manifest(man)
    for n, fn, cat, d in MONSTERS:
        frames = [fn(i) for i in range(4)]
        Wd, Hd = frames[0].size
        sh = Image.new('RGBA', (Wd * 4, Hd))
        for i, fr in enumerate(frames): sh.alpha_composite(fr, (i * Wd, 0))
        fp = f'monsters/{n}.png'; sh.save(os.path.join(OUT, fp)); preview(sh, os.path.join(MD, f'{n}_x4.png'))
        man = load_manifest()
        add_entry(man, {"name": n, "category": cat, "file": fp, "frame": [Wd, Hd], "frames": 4, "labels": LABELS,
                        "anims": {"idle": {"col": 0, "fps": 2, "loop": True}, "move": {"col": 1, "fps": 4, "loop": True, "seq": [0, 1]}, "attack": {"col": 2, "fps": 6, "loop": False}, "hurt": {"col": 3, "fps": 6, "loop": False}},
                        "desc": d})
        save_manifest(man)
    # preview strip
    BG = (58, 52, 74, 255)
    strip = Image.new('RGBA', (4 * 64 + 8, len(MONSTERS) * 68 + 4), BG)
    for i, (n, *_ ) in enumerate(MONSTERS):
        im = Image.open(os.path.join(OUT, f'monsters/{n}.png'))
        fw = im.height
        for k in range(4): strip.alpha_composite(im.crop((k * fw, 0, (k + 1) * fw, fw)), (4 + k * 64 + (64 - fw) // 2, 4 + i * 68 + (64 - fw)))
    preview(strip, os.path.join(OUT, 'previews', 'monsters_x4.png'), 3)
    print('ok')
