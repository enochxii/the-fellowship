"""v2 pets (32x32) and mounts (64x64): one chibi quadruped rig + swappable parts.
Sheet: 4 cols (idle, walk_a, walk_b, action) x 4 rows (down, up, left, right). left = mirrored right."""
import sys, math; sys.path.insert(0, '/workspace/work/sprites-blitz/_src')
from common import *
from chibi import cr
COLS = ['idle', 'walk_a', 'walk_b', 'action']
ROWS = ['down', 'up', 'left', 'right']

SPECIES = {
 'starfox':  dict(kind='pet', name='Starfox Cub', S=32, bw=13, bh=8, hr=8, legl=5, legw=3, fur=(250, 184, 110), belly=(255, 240, 214), head=None, snout='fox', ears='fox', act='pounce',
                  defaults=dict(horns='star_horns', back='none', tail='fox_tails', mane='none', feet='paws', saddle='none', face='happy')),
 'wyrm':     dict(kind='pet', name='Pocket Wyrm', S=32, bw=13, bh=8, hr=8, legl=4, legw=3, fur=(240, 124, 112), belly=(255, 222, 168), head=None, snout='dragon', ears=None, act='fire',
                  defaults=dict(horns='wyrm_horns', back='dragon_wings', tail='wyrm_tail', mane='none', feet='dragon_claws', saddle='none', face='happy')),
 'tortoise': dict(kind='pet', name='Mossy Tortoise', S=32, bw=15, bh=7, hr=6, legl=3, legw=4, fur=(170, 210, 130), belly=(240, 232, 176), head=None, snout=None, ears=None, act='spin',
                  defaults=dict(horns='none', back='moss_shell', tail='puff_tail', mane='none', feet='paws', saddle='none', face='sleepy')),
 'griffin':  dict(kind='mount', name='Sky Griffin', S=64, bw=26, bh=15, hr=11, legl=12, legw=5, fur=(226, 190, 132), belly=(246, 226, 186), head=(252, 250, 244), snout='beak', ears=None, act='leap',
                  defaults=dict(horns='griffin_crest', back='feather_wings', tail='griffin_plume', mane='fluffy_mane', feet='dragon_claws', saddle='leather_saddle', face='happy')),
 'stag':     dict(kind='mount', name='Crystal Stag', S=64, bw=24, bh=13, hr=10, legl=16, legw=4, fur=(204, 200, 246), belly=(250, 250, 255), head=None, snout='deer', ears='deer', act='gallop',
                  defaults=dict(horns='crystal_antlers', back='none', tail='puff_tail', mane='fluffy_mane', feet='hooves', saddle='crystal_saddle', face='starry')),
 'boar':     dict(kind='mount', name='Warboar', S=64, bw=30, bh=17, hr=12, legl=10, legw=6, fur=(172, 124, 96), belly=(214, 176, 146), head=None, snout='pig', ears='small', act='charge',
                  defaults=dict(horns='boar_tusks', back='none', tail='boar_tail', mane='bristle_mane', feet='armored_boots', saddle='war_saddle', face='fierce')),
}

def rig(sp, view, f):
    P = SPECIES[sp]; S = P['S']; k = S / 32
    bw, bh, hr, legl = P['bw'], P['bh'], P['hr'], P['legl']
    g = S - 2
    act = f == 'action'
    lift = {'idle': 0, 'walk_a': -1, 'walk_b': 0, 'action': 0}[f]
    if act and P['act'] in ('pounce', 'leap', 'gallop'): lift = -round(3 * k) if P['act'] != 'leap' else -round(4 * k)
    by = g - legl - bh / 2 + lift
    r = dict(S=S, k=k, sp=sp, view=view, f=f, bw=bw, bh=bh, hr=hr, g=g, by=by, P=P)
    s = max(2, round(legl * 0.45))
    if view == 'side':
        bx = S / 2 - 1 * k
        r['bx'] = bx
        r['body'] = (bx - bw / 2, by - bh / 2, bx + bw / 2, by + bh / 2)
        hx = bx + bw / 2 - hr * 0.15; hy = by - bh / 2 - hr * 0.3
        if sp == 'stag': hy -= 3 * k; hx -= 1 * k
        if act and P['act'] == 'charge': hy += 3 * k; hx += 2 * k
        if act and P['act'] == 'spin': hx -= 2 * k; hy += 1 * k
        r['headc'] = (hx, hy)
        fx, bxh = bx + bw * 0.28, bx - bw * 0.28; hy0 = by + bh * 0.15
        off = {'idle': (0, 0, 0, 0), 'walk_a': (s, -s, -s, s), 'walk_b': (-s, s, s, -s)}.get(f)
        if act: off = (s + 1, -s, s, -s - 1) if P['act'] != 'spin' else (0, 0, 0, 0)
        nfl, nbl, ffl, fbl = off
        lif = lambda o: g - (1 if (f.startswith('walk') and o > 0) else 0) - (round(legl * 0.35) if act and P['act'] in ('pounce', 'leap', 'gallop') and o > 0 else 0)
        r['legs'] = [((fx - 2 * k, hy0), (fx - 2 * k + ffl, lif(ffl)), True), ((bxh - 2 * k, hy0), (bxh - 2 * k + fbl, lif(fbl)), True),
                     ((fx, hy0), (fx + nfl, lif(nfl)), False), ((bxh, hy0), (bxh + nbl, lif(nbl)), False)]
        r['tail'] = (bx - bw / 2 + 1, by - bh * 0.15)
        r['back'] = (bx - 1 * k, by - bh / 2)
        r['seat'] = (bx - 2 * k, by - bh / 2 - 1)
    else:
        cx = S / 2; r['bx'] = cx
        if view == 'down':
            r['body'] = (cx - bw * 0.4, by - bh / 2 - 1, cx + bw * 0.4, by + bh / 2)
            low = P['kind'] == 'mount'
            r['headc'] = (cx, by - (hr * 0.1 if low else bh * 0.25 + hr * 0.25))
            if sp == 'stag': r['headc'] = (cx, by - hr * 0.5)
        else:
            r['body'] = (cx - bw * 0.42, by - bh / 2 - 1, cx + bw * 0.42, by + bh / 2 + 1)
            r['headc'] = (cx, by - bh / 2 - hr * 0.45)
        lx = bw * 0.18; bxl = bw * 0.32
        a = {'idle': (0, 0), 'walk_a': (2, 0), 'walk_b': (0, 2), 'action': (1, 1)}[f]
        hy0 = by + bh * 0.1
        r['legs'] = [((cx - bxl, hy0), (cx - bxl, g - 1 - a[1]), True), ((cx + bxl - 1, hy0), (cx + bxl - 1, g - 1 - a[0]), True),
                     ((cx - lx, hy0), (cx - lx, g - a[0]), False), ((cx + lx - 1, hy0), (cx + lx - 1, g - a[1]), False)]
        r['tail'] = (cx + bw * 0.3, by - bh * 0.4) if view == 'down' else (cx, by - bh * 0.1)
        r['back'] = (cx, by - bh / 2)
        r['seat'] = (cx, by - bh / 2 - 1)
    hx, hy = r['headc']
    r['head'] = (hx - hr, hy - hr * 0.92, hx + hr, hy + hr * 0.92)
    return r

def M(r, fn, *a):
    return fn(*a, W=r['S'], H=r['S'])
def E(r, b): return ell(b, r['S'], r['S'])
def Rc(r, b): return rect(b, r['S'], r['S'])
def Pg(r, pts): return poly(pts, r['S'], r['S'])
def Ln(r, a, b, w): return line(a, b, w, r['S'], r['S'])

def silhouette(r):
    m = E(r, r['body']) | E(r, r['head'])
    for a, b, _ in r['legs']: m |= Ln(r, a, b, r['P']['legw'])
    return m

# ---------------- body layer ----------------
def draw_body(c, r):
    P = r['P']; F = cr(P['fur']); Fd = cr(shade(P['fur'], 0.86)); Bl = cr(P['belly']); Hd = cr(P['head'] or P['fur'])
    v = r['view']; hx, hy = r['headc']; hr = r['hr']; k = r['k']; lw = P['legw']
    if v == 'up':  # head behind body
        draw_head(c, r, Hd)
    for a, b, far in r['legs']:
        if far: c.part(Ln(r, a, b, lw), Fd, dye='fur')
    # neck for stag / griffin side
    if v == 'side' and r['sp'] in ('stag', 'griffin'):
        x0, y0, x1, y1 = r['body']
        c.part(Ln(r, (x1 - 4 * k, y0 + 3 * k), (hx - 1, hy + 2), round(5 * k)), F, dye='fur')
    body = E(r, r['body'])
    c.part(body, F, dye='fur')
    x0, y0, x1, y1 = r['body']
    if v == 'side':
        c.part(E(r, (x0 + 3 * k, (y0 + y1) / 2, x1 - 3 * k, y1)) & body & ~E(r, (x0, y0 - 1, x1, y1 - 2 * k)), Bl, outline=False, dye='belly')
    elif v == 'down':
        c.part(E(r, ((x0 + x1) / 2 - (x1 - x0) * 0.25, (y0 + y1) / 2, (x0 + x1) / 2 + (x1 - x0) * 0.25, y1 - 1)), Bl, outline=False, dye='belly')
    if r['sp'] == 'stag':  # spots
        for (dx, dy) in [(-0.25, -0.2), (0.05, -0.25), (-0.05, 0.05), (0.25, -0.1)]:
            sx, sy = (x0 + x1) / 2 + dx * (x1 - x0), (y0 + y1) / 2 + dy * (y1 - y0)
            c.part(E(r, (sx - k, sy - k, sx + k, sy + k)), cr((250, 250, 255)), outline=False)
    for a, b, far in r['legs']:
        if not far: c.part(Ln(r, a, b, lw), F, dye='fur')
    if v != 'up': draw_head(c, r, Hd)
    fx_action(c, r)

def draw_head(c, r, Hd):
    P = r['P']; v = r['view']; hx, hy = r['headc']; hr = r['hr']; k = r['k']
    ears = P['ears']
    if ears and v != 'up':
        if ears == 'fox': ear = lambda sx: Pg(r, [(hx + sx * hr * 0.25, hy - hr * 0.6), (hx + sx * hr * 0.9, hy - hr * 0.45), (hx + sx * hr * 0.75, hy - hr * 1.35)])
        elif ears == 'deer': ear = lambda sx: E(r, (hx + sx * hr * 0.75 - hr * 0.45, hy - hr * 0.75, hx + sx * hr * 0.75 + hr * 0.45, hy - hr * 0.35))
        else: ear = lambda sx: Pg(r, [(hx + sx * hr * 0.3, hy - hr * 0.7), (hx + sx * hr * 0.85, hy - hr * 0.5), (hx + sx * hr * 0.75, hy - hr * 1.1)])
        sides = (-1, 1) if v == 'down' else (-1,)
        for sx in sides: c.part(ear(sx), Hd, dye='fur')
    if ears and v == 'up':
        for sx in (-1, 1): c.part(Pg(r, [(hx + sx * hr * 0.3, hy - hr * 0.6), (hx + sx * hr * 0.9, hy - hr * 0.4), (hx + sx * hr * 0.75, hy - hr * 1.25)]), Hd, dye='fur')
    c.part(E(r, r['head']), Hd, dye='fur' if not P['head'] else 'head')
    sn = P['snout']
    if v == 'up' or not sn: return
    cream = cr(P['belly']); dark = (70, 46, 60)
    if v == 'side':
        if sn == 'beak':
            c.part(Pg(r, [(hx + hr * 0.6, hy - hr * 0.2), (hx + hr * 1.35, hy + hr * 0.05), (hx + hr * 1.15, hy + hr * 0.45), (hx + hr * 0.6, hy + hr * 0.35)]), cr((250, 200, 90)), dye='beak')
        elif sn == 'pig':
            c.part(E(r, (hx + hr * 0.6, hy, hx + hr * 1.2, hy + hr * 0.6)), cr((240, 170, 170)), dye='snout')
            c.px(int(hx + hr * 1.05), int(hy + hr * 0.3), dark)
        else:
            c.part(E(r, (hx + hr * 0.35, hy + hr * 0.05, hx + hr * 1.12, hy + hr * 0.62)), cream, dye='belly')
            c.px(int(hx + hr * 1.05), int(hy + hr * 0.2), dark)
    else:
        if sn == 'beak':
            c.part(Pg(r, [(hx - hr * 0.3, hy + hr * 0.15), (hx + hr * 0.3, hy + hr * 0.15), (hx, hy + hr * 0.7)]), cr((250, 200, 90)), dye='beak')
        elif sn == 'pig':
            c.part(E(r, (hx - hr * 0.35, hy + hr * 0.2, hx + hr * 0.35, hy + hr * 0.65)), cr((240, 170, 170)), dye='snout')
            c.px(int(hx - 1 * k), int(hy + hr * 0.42), dark); c.px(int(hx + 1 * k), int(hy + hr * 0.42), dark)
        else:
            c.part(E(r, (hx - hr * 0.42, hy + hr * 0.18, hx + hr * 0.42, hy + hr * 0.72)), cream, outline=False, dye='belly')
            c.px(int(hx), int(hy + hr * 0.3), dark)

def fx_action(c, r):
    if r['f'] != 'action': return
    P = r['P']; S = r['S']; k = r['k']; hx, hy = r['headc']; hr = r['hr']; v = r['view']
    a = P['act']
    if a == 'pounce' or a == 'gallop':
        col = (255, 236, 130) if a == 'pounce' else (170, 230, 255)
        pts = [(4, 6), (8, 3), (3, 13), (7, 18)] if a == 'pounce' else [(6, 30), (3, 22), (10, 40), (2, 36), (8, 18)]
        for (x, y) in pts:
            x, y = x * (k if a == 'pounce' else 1), y * (k if a == 'pounce' else 1)
            for dx, dy in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]: c.px(int(x + dx), int(y + dy), col)
            c.px(int(x), int(y), (255, 255, 255))
    elif a == 'fire' and v != 'up':
        fx = hx + hr * (1.4 if v == 'side' else 0); fy = hy + hr * (0.2 if v == 'side' else 1.2)
        c.part(E(r, (fx - 2, fy - 2, fx + 3, fy + 2)), cr((255, 170, 80)), outline=False)
        c.part(E(r, (fx - 1, fy - 1, fx + 1, fy + 1)), cr((255, 240, 150)), outline=False)
        c.px(int(fx + 4), int(fy - 2), (255, 200, 90))
    elif a == 'spin':
        for t in range(0, 360, 40):
            rr = r['bw'] * 0.75; x = S / 2 + math.cos(math.radians(t)) * rr; y = r['by'] + math.sin(math.radians(t)) * rr * 0.45
            c.px(int(x), int(y), (200, 240, 210))
        for (x, y) in [(3, 8), (27, 6), (28, 20)]: c.px(x, y, (120, 200, 100)); c.px(x + 1, y, (160, 220, 120))
    elif a == 'leap':
        for i in range(3):
            y = r['g'] - 2 - i * 4; x0 = 6 + i * 3
            c.part(Ln(r, (x0, y), (x0 + 14, y - 1), 1), cr((220, 240, 255)), outline=False)
    elif a == 'charge':
        for (x, y, rr) in [(6, 58, 4), (12, 60, 3), (3, 52, 3)]:
            if v == 'up': y -= 2
            c.part(E(r, (x - rr, y - rr, x + rr, y + rr)), cr((226, 210, 186)), outline=False)

# ---------------- parts ----------------
def behind_mask(r): return dilate(silhouette(r))

def horns(c, r, kind):
    v = r['view']; hx, hy = r['headc']; hr = r['hr']; k = r['k']
    if kind == 'none': return
    if v == 'side': spots = [(hx - hr * 0.15, -1)]
    else: spots = [(hx - hr * 0.45, -1), (hx + hr * 0.45, 1)]
    top = hy - hr * 0.8
    for (x, sx) in spots:
        if v == 'side': sx = -1
        if kind == 'star_horns':
            c.part(Ln(r, (x, top + 2 * k), (x + sx * 1 * k, top - 2 * k), max(1, round(k))), cr((250, 220, 160)), dye='horn')
            sx0, sy0 = x + sx * 1 * k, top - 3 * k
            m = Rc(r, (sx0 - 2 * k, sy0, sx0 + 2 * k, sy0)) | Rc(r, (sx0, sy0 - 2 * k, sx0, sy0 + 2 * k)) | Rc(r, (sx0 - k, sy0 - k, sx0 + k, sy0 + k))
            c.part(m, cr((255, 222, 100)), dye='horn')
        elif kind == 'wyrm_horns':
            mid = (x + sx * 1.5 * k - (2 * k if v == 'side' else 0), top - 2 * k); tip = (x + sx * 2 * k - (4 * k if v == 'side' else 0), top - 3 * k)
            c.part(Ln(r, (x, top + 2 * k), mid, round(2 * k)) | Ln(r, mid, tip, max(1, round(k))), cr((250, 236, 200)), dye='horn')
        elif kind == 'fox_ears':
            m = Pg(r, [(x - 3 * k, top + 3 * k), (x + 3 * k, top + 3 * k), (x + sx * 1 * k, top - 5 * k)])
            c.part(m, cr(shade(r['P']['fur'], 1.05)), dye='ear')
            c.part(Pg(r, [(x - 1.2 * k, top + 2 * k), (x + 1.2 * k, top + 2 * k), (x + sx * 0.6 * k, top - 2 * k)]), cr((255, 170, 186)), outline=False, dye='ear2')
        elif kind == 'griffin_crest':
            if v == 'side' and sx != -1: continue
            for i, (dx, dy) in enumerate([(-4, -1.5), (-3, -3), (-1.5, -4)]):
                c.part(Ln(r, (x, top + 2 * k), (x + dx * k * (1 if v == 'side' else -sx), top + dy * k), max(1, round(1.5 * k))), cr([(200, 226, 255), (170, 204, 250), (226, 240, 255)][i]), dye='crest')
        elif kind == 'crystal_antlers':
            L = hr * 1.1; d = sx if v != 'side' else -1
            base = (x, top + 1 * k); mid = (x + d * L * 0.3, top - L * 0.55); tip = (x + d * L * 0.15, top - L)
            m = Ln(r, base, mid, round(2 * k)) | Ln(r, mid, tip, round(1.5 * k)) | Ln(r, mid, (x + d * L * 0.75, top - L * 0.75), round(1.5 * k)) | Ln(r, (x + d * L * 0.1, top - L * 0.25), (x - d * L * 0.2, top - L * 0.6), max(1, round(k)))
            c.part(m, cr((150, 210, 250)), dye='crystal')
            c.px(int(tip[0]), int(tip[1]), (255, 255, 255))
        elif kind == 'boar_tusks':
            if v == 'up': return
            if v == 'side':
                b0 = (hx + hr * 0.75, hy + hr * 0.55); c.part(Ln(r, b0, (b0[0] + 2 * k, b0[1] - 4 * k), round(2 * k)), cr((252, 246, 226)), dye='tusk'); return
            b0 = (hx + sx * hr * 0.45, hy + hr * 0.55)
            c.part(Ln(r, b0, (b0[0] + sx * 2 * k, b0[1] - 4 * k), round(2 * k)), cr((252, 246, 226)), dye='tusk')

def back(c, r, kind):
    if kind == 'none': return
    v = r['view']; k = r['k']; ax, ay = r['back']; bw, bh = r['bw'], r['bh']; f = r['f']
    if kind in ('feather_wings', 'dragon_wings'):
        wl = bw * 0.62 if r['P']['kind'] == 'mount' else bw * 0.6
        up = {'idle': 0.0, 'walk_a': 0.25, 'walk_b': -0.15, 'action': 0.6}[f]
        col = (240, 246, 255) if kind == 'feather_wings' else (200, 120, 170)
        R = cr(col)
        def wing(sx, ox):
            return Pg(r, [(ox + sx * 2 * k, ay + 2 * k), (ox + sx * wl * 0.35, ay - wl * (0.75 + up)), (ox + sx * wl, ay - wl * (0.55 + up)),
                         (ox + sx * wl * 0.95, ay - wl * (0.2 + up * 0.5)), (ox + sx * wl * 0.55, ay - wl * 0.05), (ox - sx * 2 * k, ay + 2 * k)])
        if v == 'side':
            m = wing(-1, ax + 2 * k)
            c.part(m, R, dye='wing')
            lines_(c, r, m, ax + 2 * k, ay, -1, wl, up, kind)
        else:
            B = behind_mask(r) if v == 'down' else None
            for sx in (-1, 1):
                m = wing(sx, ax + sx * bw * 0.2) if v == 'up' else Pg(r, [(ax + sx * bw * 0.25, ay + 2 * k), (ax + sx * (bw * 0.25 + wl * 0.55), ay - wl * (0.7 + up)), (ax + sx * (bw * 0.25 + wl * 0.75), ay - wl * (0.3 + up * 0.5)), (ax + sx * bw * 0.35, ay + 3 * k)])
                c.part(m, R, behind=B, dye='wing')
                if v == 'up': lines_(c, r, m, ax + sx * bw * 0.2, ay, sx, wl, up, kind)
        return
    # shells
    x0, y0, x1, y1 = r['body']; cx = (x0 + x1) / 2
    if kind == 'moss_shell': col, top = (120, 176, 96), (186, 226, 140)
    else: col, top = (176, 140, 110), (210, 180, 150)
    if v == 'side': m = E(r, (x0 - 2 * k, y0 - bh * 0.85, x1 - 2 * k, y1 - bh * 0.25)) & Rc(r, (0, 0, r['S'], y1 - bh * 0.3))
    elif v == 'down': m = E(r, (x0 - 2 * k, y0 - bh * 0.7, x1 + 2 * k, y1 - bh * 0.3)) & Rc(r, (0, 0, r['S'], y1 - bh * 0.35))
    else: m = E(r, (x0 - 1 * k, y0 - bh * 0.7, x1 + 1 * k, y1 + 1 * k))
    B = None
    if v == 'down': B = dilate(E(r, r['head']))
    c.part(m, cr(col), behind=B, dye='shell')
    ys, xs = np.nonzero(m & ~(B if B is not None else np.zeros_like(m)))
    if len(ys):
        for y, x in zip(ys, xs):
            if (x + 2 * y) % 5 == 0 and (y % 3 == 0): c.px(x, y, shade(col, 0.75))
        ty = ys.min()
        if kind == 'moss_shell':
            tops = m & ~at(m, 2, 0)
            for y, x in zip(*np.nonzero(tops)):
                if x % 2 == 0: c.px(x, y, top)
            fx = int(xs.mean()); fy = ty - 1
            c.part(Rc(r, (fx, fy - 2, fx, fy + 1)), cr((110, 170, 90)), outline=False)
            c.part(E(r, (fx - 2, fy - 5, fx + 2, fy - 1)), cr((255, 150, 186)), dye='flower'); c.px(fx, fy - 3, (255, 232, 120))
        else:
            for i in range(4):
                sx = xs.min() + (i + 0.5) * (xs.max() - xs.min()) / 4
                c.part(Pg(r, [(sx - 2 * k, ty + 2 * k), (sx + 2 * k, ty + 2 * k), (sx, ty - 3 * k)]), cr((240, 230, 210)), dye='spike')

def lines_(c, r, m, ox, ay, sx, wl, up, kind):
    col = (190, 200, 236) if kind == 'feather_wings' else (150, 80, 130)
    for t in (0.45, 0.7, 0.92):
        a = (ox, ay); b = (ox + sx * wl * t, ay - wl * (0.6 + up) * (1.0 if t < 0.9 else 0.7))
        c.a = c.a
        seg = Ln(r, a, b, 1) & m & ~dilate(~m)
        c.a[seg] = (*col, 255)

def tail(c, r, kind):
    if kind == 'none': return
    v = r['view']; k = r['k']; tx, ty = r['tail']; f = r['f']
    sw = {'idle': 0, 'walk_a': 1, 'walk_b': -1, 'action': 2}[f] * k
    B = behind_mask(r) if v != 'up' else None
    d = -1 if v == 'side' else 1
    if kind == 'fox_tails':
        F = cr(r['P']['fur'] if r['sp'] == 'starfox' else (250, 184, 110))
        n = 3
        for i in range(n):
            ang = math.radians(150 + i * 22 - sw * 6) if v == 'side' else math.radians(-60 - i * 30 if v == 'down' else -120 + i * 30)
            L = 8 * k
            ex, ey = tx + math.cos(ang) * L, ty - math.sin(abs(ang)) * L * 0.9 if v == 'side' else ty + math.sin(ang) * L
            m = Ln(r, (tx, ty), (ex, ey), round(3 * k)) | E(r, (ex - 3 * k, ey - 3 * k, ex + 3 * k, ey + 3 * k))
            c.part(m, F, behind=B, dye='tail')
            c.part(E(r, (ex - 1.5 * k, ey - 3 * k, ex + 1.5 * k, ey)) & m, cr((255, 246, 230)), behind=B, outline=False)
        return
    if kind == 'wyrm_tail':
        R = cr(r['P']['fur'] if r['sp'] == 'wyrm' else (240, 124, 112))
        if v == 'side': pts = [(tx, ty), (tx - 4 * k, ty + 2 * k + sw), (tx - 8 * k, ty - 1 * k + sw)]
        elif v == 'up': pts = [(tx, ty), (tx + 1 * k + sw, ty + 5 * k), (tx - 1 * k + sw, ty + 9 * k)]
        else: pts = [(tx, ty), (tx + 4 * k, ty - 3 * k), (tx + 6 * k, ty - 7 * k)]
        m = Ln(r, pts[0], pts[1], round(3 * k)) | Ln(r, pts[1], pts[2], round(2 * k))
        e = pts[2]; m |= Pg(r, [(e[0] - 2.5 * k, e[1]), (e[0], e[1] - 2.5 * k), (e[0] + 2.5 * k, e[1]), (e[0], e[1] + 2.5 * k)])
        c.part(m, R, behind=B, dye='tail'); return
    if kind == 'griffin_plume':
        R = cr(r['P']['fur'] if r['sp'] == 'griffin' else (226, 190, 132))
        if v == 'side': a, e = (tx, ty), (tx - 9 * k, ty + 6 * k + sw)
        elif v == 'up': a, e = (tx, ty), (tx + sw, ty + 9 * k)
        else: a, e = (tx, ty), (tx + 6 * k, ty - 4 * k)
        c.part(Ln(r, a, e, round(2 * k)), R, behind=B, dye='tail')
        c.part(E(r, (e[0] - 2 * k, e[1] - 1.5 * k, e[0] + 2 * k, e[1] + 2.5 * k)), cr((170, 210, 250)), behind=B, dye='plume')
        return
    if kind == 'boar_tail':
        R = cr((120, 84, 66))
        if v == 'side': a, e = (tx, ty), (tx - 4 * k, ty + 3 * k + sw)
        elif v == 'up': a, e = (tx, ty), (tx + sw, ty + 5 * k)
        else: a, e = (tx, ty), (tx + 3 * k, ty - 3 * k)
        c.part(Ln(r, a, e, round(1.5 * k)) | E(r, (e[0] - 1.5 * k, e[1] - 1.5 * k, e[0] + 1.5 * k, e[1] + 1.5 * k)), R, behind=B, dye='tail'); return
    if kind == 'puff_tail':
        rr = 2.5 * k
        if v == 'side': e = (tx - 1 * k, ty - 1 * k)
        elif v == 'up': e = (tx, ty + 1 * k)
        else: e = (tx, ty - 1 * k)
        c.part(E(r, (e[0] - rr, e[1] - rr, e[0] + rr, e[1] + rr)), cr((252, 250, 255)), behind=B, dye='tail')

def mane(c, r, kind):
    if kind == 'none': return
    v = r['view']; hx, hy = r['headc']; hr = r['hr']; k = r['k']
    if kind == 'fluffy_mane':
        R = cr((252, 248, 255))
        if v == 'side': m = E(r, (hx - hr * 1.25, hy - hr * 0.2, hx - hr * 0.05, hy + hr * 1.2))
        elif v == 'down': m = E(r, (hx - hr * 0.95, hy + hr * 0.45, hx + hr * 0.95, hy + hr * 1.2))
        else: m = E(r, (hx - hr * 0.95, hy + hr * 0.3, hx + hr * 0.95, hy + hr * 1.25))
        B = dilate(E(r, r['head'])) if v != 'up' else None
        c.part(m, R, behind=B, dye='mane')
        ys, xs = np.nonzero(m)
        for y, x in zip(ys, xs):
            if (x * 7 + y * 3) % 11 == 0: c.px(x, y, (220, 214, 240))
    else:
        R = cr((96, 66, 60))
        x0, y0, x1, y1 = r['body']
        if v == 'side':
            for i in range(5):
                x = hx - hr * 0.6 - i * (x1 - x0) * 0.13; y = y0 + (1 if i else -2) * k
                c.part(Pg(r, [(x - 2.5 * k, y + 2 * k), (x + 2.5 * k, y + 2 * k), (x - 1 * k, y - 4 * k)]), R, dye='mane')
        else:
            for i in range(-2, 3):
                x = (x0 + x1) / 2 + i * 3 * k; y = y0 + (1 if v == 'down' else 0)
                c.part(Pg(r, [(x - 2 * k, y + 2 * k), (x + 2 * k, y + 2 * k), (x, y - 4 * k)]), R, behind=(dilate(E(r, r['head'])) if v == 'down' else None), dye='mane')

def feet(c, r, kind):
    k = r['k']; lw = r['P']['legw']
    for a, b, far in r['legs']:
        fx, fy = b
        if kind == 'paws':
            m = E(r, (fx - lw / 2 - 0.5 * k, fy - 1.5 * k, fx + lw / 2 + 0.5 * k, fy + 0.5))
            c.part(m, cr(shade(r['P']['belly'], 0.97 if not far else 0.85)), dye='paw')
        elif kind == 'dragon_claws':
            m = E(r, (fx - lw / 2 - 0.5 * k, fy - 2 * k, fx + lw / 2 + 0.5 * k, fy + 0.5))
            c.part(m, cr((246, 196, 96) if not far else (210, 160, 80)), dye='claw')
            for dx in (-1, 1): c.px(int(fx + dx * k), int(fy), (255, 250, 230))
        elif kind == 'hooves':
            c.part(Rc(r, (fx - lw / 2, fy - 2.5 * k, fx + lw / 2 - 0.5, fy)), cr((110, 86, 110) if not far else (90, 70, 96)), dye='hoof')
        elif kind == 'armored_boots':
            c.part(Rc(r, (fx - lw / 2, fy - 2.5 * k, fx + lw / 2 - 0.5, fy)), cr((200, 210, 230) if not far else (160, 170, 196)), dye='metal')
            c.px(int(fx), int(fy - 2 * k), (255, 255, 255))

def saddle(c, r, kind):
    if kind == 'none': return
    v = r['view']; k = r['k']; sx, sy = r['seat']; x0, y0, x1, y1 = r['body']; bw, bh = r['bw'], r['bh']
    if kind == 'bandana':
        hx, hy = r['headc']; hr = r['hr']
        if v == 'side': m = Pg(r, [(hx - hr * 0.6, hy + hr * 0.55), (hx + hr * 0.2, hy + hr * 0.75), (hx - hr * 0.3, hy + hr * 1.3)])
        else: m = Pg(r, [(hx - hr * 0.6, hy + hr * 0.7), (hx + hr * 0.6, hy + hr * 0.7), (hx, hy + hr * 1.3)])
        B = dilate(E(r, r['head'])) if v == 'up' else None
        c.part(m, cr((236, 110, 120)), behind=B, dye='cloth'); c.px(int(hx), int(hy + hr * 0.95), (255, 255, 255)); return
    col = {'leather_saddle': (176, 116, 78), 'crystal_saddle': (130, 180, 236), 'war_saddle': (150, 100, 76)}[kind]
    trim = {'leather_saddle': (246, 206, 104), 'crystal_saddle': (236, 246, 255), 'war_saddle': (200, 210, 230)}[kind]
    if v == 'side':
        blanket = Rc(r, (sx - bw * 0.28, y0 + 1 * k, sx + bw * 0.22, y0 + bh * 0.55)) & dilate(E(r, r['body']))
        seat = E(r, (sx - bw * 0.22, sy - 1.5 * k, sx + bw * 0.15, sy + 2 * k)) | Rc(r, (sx + bw * 0.1, sy - 3 * k, sx + bw * 0.15, sy))
        c.part(blanket, cr(trim if kind == 'war_saddle' else shade(col, 1.15)), dye='saddle2')
        c.part(seat, cr(col), dye='saddle')
        c.part(Ln(r, (sx, sy + 2 * k), (sx, y1 + 1 * k), max(1, round(k))), cr((110, 76, 56)), outline=False)
        c.part(Rc(r, (sx - 1.5 * k, y1 + 1 * k, sx + 1.5 * k, y1 + 2.5 * k)), cr(trim), dye='metal')
        if kind == 'crystal_saddle': c.part(E(r, (sx - 2 * k, sy - 2 * k, sx + 2 * k, sy + 1 * k)), cr((200, 240, 255)), dye='gem')
        if kind == 'war_saddle':
            for i in range(3): c.px(int(sx - bw * 0.2 + i * bw * 0.18), int(y0 + bh * 0.35), (255, 255, 255))
    else:
        band = E(r, (sx - bw * 0.36, sy - 2 * k, sx + bw * 0.36, sy + 4 * k))
        B = dilate(E(r, r['head'])) if v == 'down' else None
        c.part(band, cr(col), behind=B, dye='saddle')
        c.part(Rc(r, (sx - bw * 0.36, sy + 1 * k, sx + bw * 0.36, sy + 1 * k)) & band, cr(trim), behind=B, outline=False, dye='metal')
        if kind == 'war_saddle' and v == 'up':
            c.part(Rc(r, (sx - bw * 0.3, sy + 4 * k, sx + bw * 0.3, sy + 7 * k)) & dilate(E(r, r['body'])), cr((200, 210, 230)), dye='metal')

def face(c, r, kind):
    v = r['view']
    if v == 'up': return
    hx, hy = r['headc']; hr = r['hr']; k = r['k']
    K = (58, 36, 62); W = (255, 255, 255); CH = (255, 150, 168)
    e = 2 if k < 1.5 else 3
    eyes = [(hx - hr * 0.42, hy - hr * 0.05), (hx + hr * 0.42, hy - hr * 0.05)] if v == 'down' else [(hx + hr * 0.38, hy - hr * 0.1)]
    for (ex, ey) in eyes:
        ex, ey = int(round(ex - e / 2)), int(round(ey - e / 2))
        if kind == 'sleepy':
            for i in range(e + 1): c.px(ex + i - (1 if e > 2 else 0) + (1 if e == 2 else 0) - 1 + 1, ey + e // 2 + (1 if i in (0, e) else 0), K)
            continue
        hgt = e + 1
        for i in range(e):
            for j in range(hgt): c.px(ex + i, ey + j, K)
        if kind == 'fierce':
            for i in range(e): c.px(ex + i, ey + hgt - 1, (210, 70, 70))
            # brow slanting toward center
            cx = hx
            for i in range(e + 1):
                y = ey - 1 - (i if (ex + i) < cx else (e - i)) * 0 - (1 if ((ex + i < cx) == (i == 0)) else 0)
                c.px(ex + i - (1 if ex < cx else 0), ey - 1 - (1 if ((ex < cx and i == 0) or (ex >= cx and i == e)) else 0), K)
            c.px(ex, ey, W)
        elif kind == 'starry':
            c.px(ex, ey, (255, 236, 120)); c.px(ex + e - 1, ey + hgt - 1, (255, 236, 120)); c.px(ex + (e - 1) // 2, ey + 1, (255, 255, 200))
            c.px(ex - 1 if v == 'down' and ex < hx else ex + e, ey - 2, (255, 236, 120))
        else:
            c.px(ex, ey, W)
            if e == 3: c.px(ex + 1, ey, W); c.px(ex + 2, ey + hgt - 1, (150, 130, 210))
    # cheeks + mouth
    if v == 'down':
        for sx in (-1, 1):
            c.px(int(hx + sx * hr * 0.62), int(hy + hr * 0.3), CH)
            if e == 3: c.px(int(hx + sx * hr * 0.62) + sx, int(hy + hr * 0.3), CH)
    else:
        c.px(int(hx + hr * 0.5), int(hy + hr * 0.35), CH)
        if e == 3: c.px(int(hx + hr * 0.5) - 1, int(hy + hr * 0.35), CH)
    if kind == 'sleepy':
        zx = int(hx + hr * 0.9); zy = int(hy - hr * 1.0)
        for (x, y) in [(0, 0), (1, 0), (2, 0), (1, 1), (0, 2), (1, 2), (2, 2)]: c.px(zx + x, zy + y, (170, 190, 250))

PARTS = {
 'horns':  {'none': 'None', 'star_horns': 'Star horns', 'wyrm_horns': 'Wyrm horns', 'fox_ears': 'Big fox ears', 'griffin_crest': 'Griffin crest', 'crystal_antlers': 'Crystal antlers', 'boar_tusks': 'Curved tusks'},
 'back':   {'none': 'None', 'feather_wings': 'Feather wings', 'dragon_wings': 'Dragon wings', 'moss_shell': 'Moss shell', 'spiky_carapace': 'Spiky carapace'},
 'tail':   {'none': 'None', 'fox_tails': 'Fluffy fox tails', 'wyrm_tail': 'Wyrm tail', 'griffin_plume': 'Griffin plume', 'boar_tail': 'Spiky boar tail', 'puff_tail': 'Puff tail'},
 'mane':   {'none': 'None', 'fluffy_mane': 'Fluffy mane', 'bristle_mane': 'Bristle mane'},
 'feet':   {'paws': 'Paw pads', 'dragon_claws': 'Dragon claws', 'hooves': 'Hooves', 'armored_boots': 'Armored boots'},
 'saddle': {'none': 'None', 'bandana': 'Bandana', 'leather_saddle': 'Leather saddle', 'crystal_saddle': 'Crystal saddle', 'war_saddle': 'War saddle'},
 'face':   {'happy': 'Happy', 'starry': 'Starry-eyed', 'fierce': 'Fierce', 'sleepy': 'Sleepy'},
}
PART_ORDER = ['tail', 'feet', 'mane', 'back', 'saddle', 'horns', 'face']  # body is first
PART_FN = {'horns': horns, 'back': back, 'tail': tail, 'mane': mane, 'feet': feet, 'saddle': saddle, 'face': face}

def render_sheet(sp, fn):
    S = SPECIES[sp]['S']
    sheet = np.zeros((S * 4, S * 4, 4), np.uint8); dyes = {}
    for row, d in enumerate(ROWS):
        for col, f in enumerate(COLS):
            view = 'side' if d in ('left', 'right') else d
            r = rig(sp, view, f)
            c = Canvas(S, S); fn(c, r)
            for kk, v in c.dyes.items():
                L = dyes.setdefault(kk, [])
                for x in v:
                    if x not in L: L.append(x)
            a = c.a if d != 'left' else c.a[:, ::-1]
            sheet[row * S:(row + 1) * S, col * S:(col + 1) * S] = a
    return sheet, dyes

def seats(sp):
    S = SPECIES[sp]['S']; out = {}
    for d in ROWS:
        view = 'side' if d in ('left', 'right') else d; L = []
        for f in COLS:
            sx, sy = rig(sp, view, f)['seat']
            if d == 'left': sx = S - 1 - sx
            L.append([int(round(sx)), int(round(sy))])
        out[d] = L
    return out
