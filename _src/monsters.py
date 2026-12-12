import sys, math; sys.path.insert(0, '/workspace/work/sprites-blitz/_src')
from common import *
import common
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
MD = os.path.join(OUT, 'monsters'); os.makedirs(MD, exist_ok=True)

class Mk:
    def __init__(s, W, H): s.W, s.H = W, H; s.c = Canvas(W, H)
    def E(s, b): return ell(b, s.W, s.H)
    def R(s, b): return rect(b, s.W, s.H)
    def P(s, pts): return poly(pts, s.W, s.H)
    def Ln(s, a, b, w): return line(a, b, w, s.W, s.H)
    def part(s, m, col, **k): s.c.part(m, ramp(col) if len(col) == 3 and isinstance(col[0], int) else col, **k)
    def grad(s, m, cols, axis='y', y0=None, y1=None, outline=True):
        """dithered vertical/radial gradient through a list of colors"""
        if not m.any(): return
        if outline:
            e = dilate(m) & ~m; s.c.a[e] = (*shade(cols[-1], 0.3), 255)
        ys, xs = np.nonzero(m)
        if axis == 'y': t = (ys - ys.min()) / max(1, ys.max() - ys.min())
        else:
            cy, cx = ys.mean(), xs.mean(); d = np.hypot(ys - cy, xs - cx); t = d / max(1, d.max())
        t = t * (len(cols) - 1)
        i = np.floor(t).astype(int); f = t - i
        i2 = np.minimum(i + 1, len(cols) - 1)
        use2 = f > BAYER[ys % 4, xs % 4]
        idx = np.where(use2, i2, i)
        for k, cc in enumerate(cols):
            sel = idx == k; s.c.a[ys[sel], xs[sel]] = (*cc, 255)
    def px(s, x, y, col): s.c.px(int(x), int(y), col)
    def eye(s, cx, cy, r, look=(0, 0), closed=False, iris=(220, 40, 60)):
        if closed:
            s.part(s.R((cx - r, cy, cx + r, cy)), (40, 20, 40), outline=False); return
        s.part(s.E((cx - r, cy - r * 0.8, cx + r, cy + r * 0.8)), (236, 230, 240))
        ir = max(1, r * 0.55)
        s.part(s.E((cx - ir + look[0], cy - ir + look[1], cx + ir + look[0], cy + ir + look[1])), iris, outline=False)
        pr = max(0.5, r * 0.25)
        s.c.a[s.E((cx - pr + look[0], cy - pr + look[1], cx + pr + look[0], cy + pr + look[1]))] = (16, 8, 20, 255)
        s.px(cx - ir * 0.5 + look[0], cy - ir * 0.5 + look[1], (255, 255, 255))
    def img(s): return s.c.img()

def sheet(frames, name, cat, desc, anim='idle'):
    W, H = frames[0].size
    sh = Image.new('RGBA', (W * len(frames), H))
    for i, f in enumerate(frames): sh.alpha_composite(f, (i * W, 0))
    fn = f'monsters/{name}.png'; sh.save(os.path.join(OUT, fn)); preview(sh, os.path.join(MD, f'{name}_x4.png'))
    m = load_manifest()
    add_entry(m, {"name": name, "category": cat, "file": fn, "frame": [W, H], "frames": len(frames), "rows": [anim], "fps": 6, "desc": desc})
    save_manifest(m)

PSY = [(40, 16, 72), (110, 30, 140), (220, 60, 160), (255, 150, 90), (255, 230, 120)]
COS = [(10, 10, 40), (40, 20, 100), (90, 40, 170), (40, 120, 200), (120, 230, 220)]

def eye_cluster(f):
    m = Mk(64, 64); p = [0, 1, 2, 1][f]
    body = m.E((8 - p, 12 - p, 56 + p, 58 + p)) | m.E((4, 30, 24, 50)) | m.E((40, 26, 60, 48))
    m.grad(body, [(60, 20, 70), (140, 40, 120), (220, 90, 150)][::-1], 'r')
    for k in range(5):  # tendrils
        a = k * 1.25 + f * 0.3; x0 = 32 + math.cos(a) * 18; y0 = 40 + abs(math.sin(a)) * 12
        m.part(m.Ln((x0, y0), (x0 + math.cos(a + f) * 6, 60), 3), (150, 50, 120))
    eyes = [(32, 30, 9), (18, 22, 5), (46, 20, 5), (14, 40, 4), (50, 38, 5), (26, 48, 4), (40, 48, 4), (32, 15, 4), (10, 30, 3), (54, 28, 3)]
    for i, (x, y, r) in enumerate(eyes):
        lk = [(-1, 0), (0, -1), (1, 0), (0, 1)][(f + i) % 4]
        m.eye(x, y, r, lk if r > 3 else (0, 0), closed=(i % 4 == f and i > 0), iris=[(220, 40, 60), (60, 200, 120), (250, 200, 40)][i % 3])
    return m.img()

def melting_idol(f):
    m = Mk(64, 64)
    head = m.R((14, 6, 50, 40)) | m.E((12, 2, 52, 22))
    drips = m.R((0, 0, 0, 0))
    for i, x in enumerate([16, 22, 29, 36, 43, 48]):
        L = 8 + ((i * 5 + f * 3) % 12)
        drips |= m.Ln((x, 38), (x, 38 + L), 4) | m.E((x - 3, 36 + L, x + 2, 41 + L))
    m.part(m.R((20, 56, 44, 62)), (80, 60, 100))
    m.grad(head | drips, [(255, 236, 140), (236, 170, 50), (190, 90, 40), (120, 40, 60)], 'y')
    m.part(m.R((18, 19, 28, 22)), (40, 20, 30), outline=False); m.part(m.R((36, 19, 46, 22)), (40, 20, 30), outline=False)
    for (x0) in (20, 38):
        m.c.a[m.R((x0 + 2, 20, x0 + 5, 21))] = (120, 255, 240, 255)
    m.eye(32, 11, 4, (0, [0, -1, 0, 1][f]), iris=(60, 220, 255))
    m.part(m.R((26, 30, 38, 32)), (90, 30, 40), outline=False)
    for k in range(4):  # floating glyph sparks
        a = f * 0.8 + k * 1.57; m.px(32 + math.cos(a) * 28, 26 + math.sin(a) * 22, (255, 255, 200))
    return m.img()

def seraph(f, S=96):
    m = Mk(S, S); c = S // 2
    for k in range(12):  # tentacle halo
        a = k * math.pi / 6 + f * 0.12
        pts = []
        for j in range(6):
            r = 22 + j * 4; w = math.sin(j * 1.1 + f * 1.57 + k) * 0.18
            pts.append((c + math.cos(a + w) * r, c - 4 + math.sin(a + w) * r))
        for j in range(5):
            m.part(m.Ln(pts[j], pts[j + 1], max(1, 5 - j)), [(160, 60, 200), (220, 80, 160), (250, 140, 120)][k % 3])
    ring = m.E((c - 24, c - 28, c + 24, c + 20)) & ~m.E((c - 19, c - 23, c + 19, c + 15))
    m.grad(ring, [(255, 250, 200), (255, 210, 90), (240, 120, 60)], 'r')
    for side in (-1, 1):  # wings
        for j in range(4):
            y = c - 6 + j * 6 + [0, -1, -2, -1][f]
            m.part(m.P([(c + side * 8, c + j * 3), (c + side * (40 - j * 5), y - 10), (c + side * (34 - j * 5), y + 2)]), [(250, 250, 255), (210, 220, 255), (170, 180, 240), (140, 140, 220)][j])
    core = m.E((c - 12, c - 14, c + 12, c + 10))
    m.grad(core, PSY[::-1], 'r')
    m.eye(c, c - 2, 8, [(0, 0), (-2, 0), (0, 1), (2, 0)][f], iris=(250, 210, 40))
    for k in range(3):
        y = c + 14 + k * 5; m.eye(c + (k - 1) * 9, y, 3, closed=(k == f % 3), iris=(80, 220, 255))
    return m.img()

def spore_spirit(f):
    m = Mk(64, 64); b = [0, -1, -2, -1][f]
    ghost = m.P([(22, 28 + b), (42, 28 + b), (46, 50 + b), (40, 58 + b), (34, 52 + b), (28, 60 + b), (22, 52 + b), (18, 50 + b)])
    m.grad(ghost, [(220, 255, 230), (120, 220, 200), (60, 120, 160)], 'y')
    cap = m.E((6, 6 + b, 58, 36 + b)) & m.R((0, 0, 63, 30 + b))
    m.grad(cap, [(255, 120, 200), (200, 40, 140), (110, 20, 100)], 'y')
    m.part(m.R((10, 28 + b, 54, 31 + b)), (250, 220, 200))
    for (x, y, r) in [(18, 14, 3), (32, 10, 4), (46, 15, 3), (25, 22, 2), (40, 22, 2)]:
        m.part(m.E((x - r, y - r + b, x + r, y + r + b)), (255, 250, 220))
    m.eye(27, 39 + b, 3, (0, 1), iris=(40, 40, 60)); m.eye(37, 39 + b, 3, (0, 1), iris=(40, 40, 60))
    m.part(m.E((30, 45 + b, 34, 48 + b)), (60, 30, 60), outline=False)
    rng = np.random.RandomState(3)
    for k in range(10):
        x = rng.randint(2, 62); y = (rng.randint(0, 64) - f * 4 - k) % 64
        col = [(255, 255, 160), (180, 255, 220), (255, 180, 240)][k % 3]
        m.px(x, y, col)
        if k % 2: m.px(x + 1, y, col); m.px(x, y + 1, shade(col, 0.7))
    return m.img()

def sigil_wraith(f):
    m = Mk(64, 64); b = [0, -1, 0, 1][f]
    robe = m.P([(32, 4 + b), (48, 18 + b), (52, 52), (44, 62), (36, 56), (28, 62), (20, 56), (12, 52), (16, 18 + b)])
    m.grad(robe, [(70, 60, 110), (40, 30, 80), (20, 14, 40), (10, 6, 20)], 'y')
    m.c.a[m.E((22, 12 + b, 42, 30 + b))] = (6, 2, 12, 255)
    for x in (27, 37): m.part(m.R((x - 1, 19 + b, x + 1, 21 + b)), (120, 255, 200), outline=False)
    cx, cy, r = 32, 40, 9  # rotating sigil
    ring = m.E((cx - r, cy - r, cx + r, cy + r)) & ~m.E((cx - r + 2, cy - r + 2, cx + r - 2, cy + r - 2))
    glow = [(120, 255, 200), (180, 255, 120), (255, 240, 120), (180, 255, 120)][f]
    m.c.a[ring] = (*glow, 255)
    pts = [(cx + math.cos(f * 0.4 + k * 2 * math.pi / 5 * 2) * (r - 2), cy + math.sin(f * 0.4 + k * 2 * math.pi / 5 * 2) * (r - 2)) for k in range(5)]
    for k in range(5): m.c.a[m.Ln(pts[k], pts[(k + 1) % 5], 1)] = (*glow, 255)
    m.c.a[m.R((cx, cy, cx, cy))] = (255, 255, 255, 255)
    for side in (-1, 1):  # claws
        hx = 32 + side * 20; hy = 34 + [0, 1, 2, 1][f]
        m.part(m.Ln((32 + side * 12, 24 + b), (hx, hy), 3), (50, 40, 90))
        for d in (-2, 0, 2): m.c.a[m.Ln((hx, hy), (hx + side * 3, hy + 4 + d), 1)] = (200, 200, 230, 255)
    return m.img()

def cosmic_cat(f):
    m = Mk(64, 64); b = [0, 0, -1, 0][f]
    body = m.E((14, 30, 50, 58)) | m.E((16, 12 + b, 44, 38 + b)) | m.P([(17, 20 + b), (19, 4 + b), (27, 14 + b)]) | m.P([(43, 20 + b), (41, 4 + b), (33, 14 + b)])
    tail = m.R((0, 0, 0, 0)); tx, ty = 48, 52
    for j in range(8):
        a = -1.2 + j * 0.35 + math.sin(f * 1.57 + j * 0.5) * 0.3
        nx, ny = tx + math.cos(a) * 3, ty - math.sin(-a) * 3 - 2
        tail |= m.Ln((tx, ty), (nx, ny), 5); tx, ty = nx, ny
    m.grad(body | tail, COS, 'r')
    rng = np.random.RandomState(9 + f)
    ys, xs = np.nonzero(body | tail)
    for k in rng.choice(len(ys), 14, replace=False): m.c.a[ys[k], xs[k]] = (255, 255, 240, 255)
    m.eye(24, 24 + b, 3, (0, 0), closed=(f == 3), iris=(255, 210, 60)); m.eye(36, 24 + b, 3, (0, 0), closed=(f == 3), iris=(255, 210, 60))
    m.eye(30, 15 + b, 2, (0, 0), iris=(255, 80, 200))
    m.c.a[m.R((29, 30 + b, 31, 30 + b))] = (255, 160, 200, 255)
    for k in range(3):  # orbiting moons
        a = f * 0.5 + k * 2.1; m.part(m.E((32 + math.cos(a) * 28 - 2, 34 + math.sin(a) * 10 - 2, 32 + math.cos(a) * 28 + 2, 34 + math.sin(a) * 10 + 2)), (230, 230, 255))
    return m.img()

def pyramid_boss(f, S=96):
    m = Mk(S, S); c = S // 2
    for k in range(16):  # rays
        a = k * math.pi / 8 + f * 0.1
        m.c.a[m.Ln((c + math.cos(a) * 30, c - 6 + math.sin(a) * 30), (c + math.cos(a) * 46, c - 6 + math.sin(a) * 46), 1 + (k + f) % 2)] = (*[(255, 230, 120), (255, 150, 200)][k % 2], 255)
    for k in range(6):  # tentacles from base
        x0 = 20 + k * 11
        pts = [(x0 + math.sin(j * 0.9 + f * 1.57 + k) * 4, 78 + j * 3) for j in range(6)]
        for j in range(5): m.part(m.Ln(pts[j], pts[j + 1], max(1, 5 - j)), (120, 40, 140))
    pyr = m.P([(c, 10), (c + 38, 80), (c - 38, 80)])
    m.grad(pyr, [(255, 240, 160), (230, 160, 60), (160, 70, 90), (70, 30, 90)], 'y')
    for y in range(24, 80, 10): m.c.a[m.R((0, y, S - 1, y)) & pyr] = (90, 40, 60, 255)
    m.eye(c, 46, 13, [(0, 0), (-3, 0), (0, 2), (3, 0)][f], iris=(60, 230, 200))
    for (x, y) in [(c - 14, 66), (c, 70), (c + 14, 66), (c, 28)]:
        m.eye(x, y, 3, closed=((x + y + f) % 4 == 0), iris=(250, 80, 80))
    return m.img()

def moon_god(f, S=96):
    m = Mk(S, S); c = S // 2
    moon = m.E((10, 6, 86, 78))
    drips = m.R((0, 0, 0, 0))
    for i, x in enumerate(range(18, 80, 8)):
        L = 6 + ((i * 7 + f * 4) % 14); drips |= m.Ln((x, 66), (x, 70 + L), 5) | m.E((x - 3, 68 + L, x + 3, 74 + L))
    m.grad(moon | drips, [(250, 250, 255), (190, 200, 240), (140, 120, 210), (90, 60, 160), (50, 30, 100)], 'r')
    for (x, y, r) in [(30, 22, 5), (62, 26, 4), (70, 52, 6), (26, 56, 4)]:
        m.c.a[m.E((x - r, y - r, x + r, y + r))] = (*shade((140, 120, 210), 0.8), 255)
    m.eye(36, 38, 7, [(1, 0), (0, 1), (-1, 0), (0, -1)][f], iris=(220, 40, 120))
    m.eye(60, 38, 7, [(1, 0), (0, 1), (-1, 0), (0, -1)][f], iris=(220, 40, 120))
    m.eye(48, 22, 5, closed=(f == 2), iris=(255, 220, 60))
    m.part(m.E((38, 54, 58, 64)) & m.R((0, 58, 95, 95)), (60, 20, 60))
    for x in range(41, 56, 3): m.c.a[m.R((x, 58, x + 1, 60))] = (240, 240, 230, 255)
    for k in range(5):  # orbiting eyes
        a = f * 0.4 + k * 1.256
        m.eye(c + math.cos(a) * 42, 42 + math.sin(a) * 40, 3, (0, 0), iris=(80, 255, 160))
    return m.img()

MONSTERS = [('eye_cluster', eye_cluster, 'monster', 'Pulsing flesh-cluster of blinking, roving eyes'),
            ('melting_idol', melting_idol, 'monster', 'Golden idol head melting, third eye glows'),
            ('tentacle_seraph', seraph, 'monster', '96x96 seraph: eye core, feather wings, waving tentacle halo'),
            ('spore_spirit', spore_spirit, 'monster', 'Mushroom-capped ghost shedding spores'),
            ('sigil_wraith', sigil_wraith, 'monster', 'Hooded wraith with a rotating pentagram sigil'),
            ('cosmic_cat', cosmic_cat, 'monster', 'Starfield cat with a third eye, orbiting moons'),
            ('boss_all_seeing_pyramid', pyramid_boss, 'boss', '96x96 boss: eye pyramid with rays and tentacles'),
            ('boss_melting_moon_god', moon_god, 'boss', '96x96 boss: melting moon face with orbiting eyes')]
if __name__ == '__main__':
    for n, fn, cat, d in MONSTERS:
        sheet([fn(i) for i in range(4)], n, cat, d); print('saved', n)
