"""v2 chibi paper-doll: 48x64 frames, 4x6 grid (same contract as v1). Head ~50% of body height."""
import sys; sys.path.insert(0, '/workspace/work/sprites-blitz/_src')
from common import *
FW, FH = 48, 64
DIRS = ['down', 'up', 'left', 'right']

def cells():
    out = []
    for r, d in enumerate(DIRS):
        for c, f in enumerate(['w1', 'w2', 'w3']): out.append((c, r, d, f))
    for c, d in enumerate(DIRS): out.append((c, 4, d, 'idle'))
    for c, d in enumerate(DIRS): out.append((c, 5, d, 'act'))
    return out

def cr(base):
    """cozy pastel ramp: hi, base, shadow, dark, outline (soft hue-shifted shades, dark tinted outline)"""
    return (shade(base, 1.32, -0.01), tuple(base), shade(base, 0.82, 0.015), shade(base, 0.66, 0.03), shade(base, 0.3, 0.05))

INK = (58, 36, 62); WHITE = (255, 255, 255); CHEEK = (255, 150, 168); MOUTH = (176, 82, 98)
IRIS = (92, 70, 140); IRIS2 = (150, 130, 210)

# ---------------- pose ----------------
def pose(d, f):
    b = 1 if f in ('w1', 'w3') else 0
    p = {'b': b, 'f': f}
    if d in ('down', 'up'):
        p['view'] = 'front' if d == 'down' else 'back'
        p['head'] = (11, 14 + b, 37, 38 + b)
        p['torso'] = (16, 36 + b, 32, 48 + b)
        fl = 55 if f == 'w1' else 57; fr = 55 if f == 'w3' else 57
        p['legs'] = [((21, 46 + b), (20, fl), False), ((27, 46 + b), (28, fr), False)]
        hl, hr = (14, 46 + b), (34, 46 + b)
        if f == 'w1': hl, hr = (15, 43 + b), (34, 47 + b)
        if f == 'w3': hl, hr = (14, 47 + b), (33, 43 + b)
        if f == 'act':
            if p['view'] == 'front': hr = (37, 31)
            else: hl = (11, 31)
        p['arms'] = [((18, 39 + b), hl, False), ((30, 39 + b), hr, False)]
        if p['view'] == 'front':
            p['hand'], p['off'] = hr, hl; p['hold'] = (0.35, -1.0) if f == 'act' else (0.2, 1.0)
        else:
            p['hand'], p['off'] = hl, hr; p['hold'] = (-0.35, -1.0) if f == 'act' else (-0.2, 1.0)
    else:
        p['view'] = 'side'
        p['head'] = (12, 14 + b, 36, 38 + b)
        p['torso'] = (18, 36 + b, 30, 48 + b)
        nf, ff = {'w1': ((31, 57), (17, 55)), 'w3': ((17, 55), (31, 57))}.get(f, ((25, 57), (22, 57)))
        p['legs'] = [((23, 46 + b), ff, True), ((25, 46 + b), nf, False)]
        nh = {'w1': (19, 45 + b), 'w3': (31, 44 + b), 'act': (37, 41)}.get(f, (25, 47 + b))
        fh = {'w1': (31, 44 + b), 'w3': (19, 45 + b), 'act': (29, 40)}.get(f, (22, 46 + b))
        p['arms'] = [((22, 39 + b), fh, True), ((25, 39 + b), nh, False)]
        p['hand'], p['off'] = nh, fh
        p['hold'] = (1.0, -0.1) if f == 'act' else (0.3, 1.0)
    return p

def foot_m(p, bb, grow=0):
    fx, fy = bb
    if p['view'] == 'side': return ell((fx - 3 - grow, fy - 2 - grow, fx + 4 + grow, fy + 2 + grow))
    return ell((fx - 3 - grow, fy - 2 - grow, fx + 3 + grow, fy + 2 + grow))

def hand_m(h, r=2): return ell((h[0] - r, h[1] - r, h[0] + r, h[1] + r))

def body_mask(p):
    m = ell(p['head']) | ell(p['torso'])
    for a, bb, _ in p['legs']: m |= line(a, bb, 5) | foot_m(p, bb)
    for a, bb, _ in p['arms']: m |= line(a, bb, 4) | hand_m(bb)
    return m

def head_mask(p): return ell(p['head'])

# ---------------- body ----------------
SKINS = {'light': (255, 226, 204), 'medium': (240, 192, 152), 'tan': (204, 146, 104), 'deep': (146, 96, 70)}
HAIRS = {'brown': (156, 100, 64), 'black': (70, 62, 88), 'auburn': (214, 104, 72), 'blond': (246, 210, 120),
         'pink': (246, 160, 190), 'lavender': (182, 156, 232), 'silver': (214, 218, 232)}
HAIR_SRC = HAIRS['brown']

def eye(c, x, y, fem, side=False, flipl=False):
    rows = ["KKKK", "KWWI", "KWWI", "ILLI", "KIIK"] if not side else ["KKK", "WWI", "WWI", "ILI", "KIK"]
    cm = {'K': INK, 'W': WHITE, 'I': IRIS, 'L': IRIS2}
    for j, r in enumerate(rows):
        for i, ch in enumerate(r): c.px(x + i, y + j, cm[ch])
    if fem:
        if side: c.px(x + 3, y - 1, INK); c.px(x + 3, y, INK)
        elif flipl: c.px(x - 1, y - 1, INK); c.px(x - 1, y, INK)
        else: c.px(x + 4, y - 1, INK); c.px(x + 4, y, INK)

def face(c, p, fem):
    hx0, hy0, hx1, hy1 = p['head']; v = p['view']
    if v == 'front':
        ey = hy0 + 12
        eye(c, 17, ey, fem, flipl=True); eye(c, 27, ey, fem)
        for x in (15, 16, 31, 32): c.px(x, ey + 6, CHEEK)
        c.px(23, ey + 6, MOUTH); c.px(25, ey + 6, MOUTH); c.px(24, ey + 7, MOUTH)
    elif v == 'side':
        ey = hy0 + 12
        eye(c, 29, ey, fem, side=True)
        c.px(31, ey + 6, CHEEK); c.px(32, ey + 6, CHEEK)
        c.px(34, ey + 7, MOUTH); c.px(35, ey + 6, MOUTH)

def draw_body(c, p, fem, skin):
    S = cr(skin); Sd = cr(shade(skin, 0.9)); v = p['view']; b = p['b']
    for a, bb, far in p['legs']:
        if far: c.part(line(a, bb, 5) | foot_m(p, bb), Sd, dye='skin')
    for a, bb, far in p['arms']:
        if far: c.part(line(a, bb, 4) | hand_m(bb), Sd, dye='skin')
    tor = ell(p['torso'])
    if fem and v != 'side': tor = ell((17, 36 + b, 31, 48 + b))
    c.part(tor, S, dye='skin')
    for a, bb, far in p['legs']:
        if not far: c.part(line(a, bb, 5) | foot_m(p, bb), S, dye='skin')
    c.part(ell(p['head']), S, dye='skin')
    face(c, p, fem)
    for a, bb, far in p['arms']:
        if not far: c.part(line(a, bb, 4) | hand_m(bb), S, dye='skin')

# ---------------- hair (separate layer, z 4.5: after outer, before hat) ----------------
def hair_cap(p, side_len=16):
    hx0, hy0, hx1, hy1 = p['head']; v = p['view']
    if v == 'front':
        m = ell((hx0 - 1, hy0 - 2, hx1 + 1, hy0 + 20)) & rect((0, 0, 47, hy0 + 10))
        m |= ell((hx0 - 1, hy0 + 2, hx0 + 4, hy0 + side_len)) | ell((hx1 - 4, hy0 + 2, hx1 + 1, hy0 + side_len))
        for x in (16, 21, 26, 31):  # fringe points
            m |= poly([(x - 3, hy0 + 9), (x + 3, hy0 + 9), (x, hy0 + 12)])
        return m
    if v == 'back':
        return ell((hx0 - 1, hy0 - 2, hx1 + 1, hy1 - 1))
    m = ell((hx0 - 1, hy0 - 2, hx1 + 1, hy0 + 20)) & rect((0, 0, 47, hy0 + 10))
    m |= ell((hx0 - 1, hy0 + 2, hx0 + 12, hy1 - 3))
    m |= poly([(hx1 - 9, hy0 + 9), (hx1 - 1, hy0 + 9), (hx1 - 4, hy0 + 12)])
    return m

def hair_style(c, p, B, style):
    R = cr(HAIR_SRC); Rd = cr(shade(HAIR_SRC, 0.86)); hx0, hy0, hx1, hy1 = p['head']; v = p['view']; cx = 24
    extra_behind = np.zeros((FH, FW), bool); extra_front = np.zeros((FH, FW), bool)
    side_len = {'bob': 22, 'long': 20}.get(style, 15)
    cap = hair_cap(p, side_len)
    if style == 'spiky':
        for x, h in ((15, 5), (20, 7), (25, 8), (30, 6), (34, 4)):
            if v == 'side' and x > 30: continue
            cap |= poly([(x - 3, hy0 + 2), (x + 3, hy0 + 2), (x + (1 if v != 'back' else 0) - (2 if v == 'side' else 0), hy0 - h)])
    if style == 'long':
        if v == 'front':
            extra_front |= ell((hx0 - 3, hy0 + 4, hx0 + 4, hy1 + 8)) | ell((hx1 - 4, hy0 + 4, hx1 + 3, hy1 + 8))
        elif v == 'back': extra_front |= ell((hx0 - 2, hy0 + 2, hx1 + 2, hy1 + 9))
        else: extra_front |= ell((hx0 - 2, hy0 + 4, hx0 + 9, hy1 + 9))
    if style == 'bob' and v == 'back': cap |= ell((hx0 - 2, hy0 - 2, hx1 + 2, hy1 + 2))
    if style == 'ponytail':
        if v == 'front': extra_behind |= line((hx1 - 2, hy0 + 6), (hx1 + 6, hy1 + 1), 6) | ell((hx1 + 1, hy1 - 6, hx1 + 8, hy1 + 4))
        elif v == 'back': extra_front |= line((cx, hy0 + 6), (cx + 1, hy1 + 7), 6) | ell((cx - 3, hy1 + 2, cx + 5, hy1 + 9))
        else: extra_behind |= line((hx0 + 2, hy0 + 6), (hx0 - 4, hy1 + 3), 6) | ell((hx0 - 8, hy1 - 3, hx0 - 1, hy1 + 6))
    if style == 'buns':
        if v == 'side': extra_front |= ell((hx0 - 1, hy0 - 4, hx0 + 9, hy0 + 6))
        else: extra_front |= ell((hx0 - 3, hy0 - 4, hx0 + 7, hy0 + 6)) | ell((hx1 - 7, hy0 - 4, hx1 + 3, hy0 + 6))
    if extra_behind.any(): c.part(extra_behind, Rd, behind=B, dye='hair')
    if style in ('buns',): c.part(extra_front, Rd, dye='hair')
    c.part(cap, R, dye='hair')
    if extra_front.any() and style != 'buns': c.part(extra_front, R, dye='hair')
    if style == 'ponytail':  # tie
        tie = (cr((240, 110, 140)))
        if v == 'back': c.part(rect((cx - 2, hy0 + 6, cx + 3, hy0 + 8)), tie, outline=False)
        elif v == 'side': c.part(rect((hx0, hy0 + 6, hx0 + 2, hy0 + 9)), tie, outline=False)
    if style == 'buns' and v != 'side':
        for x in (hx0 + 2, hx1 - 2): c.px(x, hy0 - 1, R[0]); c.px(x + 1, hy0 - 2, R[0])
    # shine
    if v != 'back':
        for i in range(4): c.px(hx0 + 6 + i, hy0 + 2 + (1 if i in (0, 3) else 0), R[0])
    else:
        for i in range(5): c.px(hx0 + 8 + i, hy0 + 3 + (1 if i in (0, 4) else 0), R[0])

HAIR_STYLES = {'short': 'Short', 'spiky': 'Spiky', 'ponytail': 'Ponytail', 'buns': 'Twin buns', 'long': 'Long', 'bob': 'Bob'}
HAIR_DEFAULT = {'male': 'short', 'female': 'ponytail'}

# ---------------- garment helpers ----------------
def torso_m(p, grow=1, hem=None):
    t = ell(p['torso'])
    for _ in range(grow): t = dilate(t)
    if hem is not None:
        x0, y0, x1, y1 = p['torso']; t |= rect((x0 + 1 - grow, y0 + 4, x1 - 1 + grow, hem + p['b']))
    return t

def sleeves(p, frac, w=6, far=None):
    m = np.zeros((FH, FW), bool)
    for a, bb, isf in p['arms']:
        if far is not None and isf != far: continue
        e = (a[0] + (bb[0] - a[0]) * frac, a[1] + (bb[1] - a[1]) * frac)
        m |= line(a, e, w)
    return m

def legs_to(p, bot, w=7, far=None):
    m = np.zeros((FH, FW), bool)
    for a, bb, isf in p['legs']:
        if far is not None and isf != far: continue
        t = (bot - a[1]) / max(1, bb[1] - a[1]); t = min(1, t)
        m |= line(a, (a[0] + (bb[0] - a[0]) * t, a[1] + (bb[1] - a[1]) * t), w)
    return m

def feet(p, far=None, grow=1):
    m = np.zeros((FH, FW), bool)
    for a, bb, isf in p['legs']:
        if far is not None and isf != far: continue
        m |= foot_m(p, bb, grow)
    return m

def boots(p, far=None):
    m = np.zeros((FH, FW), bool)
    for a, bb, isf in p['legs']:
        if far is not None and isf != far: continue
        m |= foot_m(p, bb, 1) | (line(a, bb, 7) & rect((0, bb[1] - 4, 47, 63)))
    return m

def outfit(c, p, top, bottom, shoe, sleeve=1.0, hem=48, belt=None, pants_bot=56, boot=False):
    sd = lambda col: cr(shade(col, 0.88))
    if bottom: c.part(legs_to(p, pants_bot, far=True), sd(bottom), dye='pants')
    if shoe: c.part(boots(p, far=True) if boot else feet(p, far=True), sd(shoe), dye='shoes')
    c.part(sleeves(p, sleeve, far=True), sd(top), dye='cloth')
    if bottom: c.part(legs_to(p, pants_bot, far=False), cr(bottom), dye='pants')
    if shoe: c.part(boots(p, far=False) if boot else feet(p, far=False), cr(shoe), dye='shoes')
    c.part(torso_m(p, 1, hem), cr(top), dye='cloth')
    c.part(sleeves(p, sleeve, far=False), cr(top), dye='cloth')
    if belt:
        x0, y0, x1, y1 = p['torso']; by = 45 + p['b']
        c.part(rect((x0, by, x1, by + 1)) & torso_m(p, 1, hem), cr(belt), outline=False, dye='belt')
        if p['view'] == 'front': c.part(rect((23, by, 25, by + 1)), cr((246, 210, 110)), outline=False)

def skirt_m(p, top=44, hem=55, flare=3):
    b = p['b']; x0, y0, x1, y1 = p['torso']
    if p['view'] == 'side':
        xs = [bb[0] for _, bb, _ in p['legs']]
        return poly([(x0 + 1, top + b), (x1 - 1, top + b), (min(36, max(xs) + 3), hem), (max(12, min(xs) - 3), hem)])
    return poly([(x0 + 1, top + b), (x1 - 1, top + b), (x1 + flare, hem), (x0 - flare, hem)])

def stars_on(c, m, col=(255, 226, 120), step=5, seed=0):
    ys, xs = np.nonzero(m)
    for y, x in zip(ys, xs):
        if (x * 3 + y * 5 + seed) % 23 == 0 and m[y, x]:
            c.px(x, y, col)

GOLD = (246, 206, 104); STEEL = (204, 214, 232); LEATHER = (176, 120, 80); WOOD = (190, 134, 86)

# ---------------- layers ----------------
def L_underwear(c, p, style, col):
    b = p['b']; x0, y0, x1, y1 = p['torso']
    m = rect((x0 + 2, 45 + b, x1 - 2, 49 + b)) | legs_to(p, 49 + b, w=6)
    if style in ('shorts', 'sports'): m |= legs_to(p, 51 + b, w=7)
    c.part(m, cr(col), dye='cloth')
    if style == 'sports':
        c.part(rect((x0, 39 + b, x1, 43 + b)) & dilate(ell(p['torso'])), cr((246, 160, 186)), dye='cloth2')

def L_citizen_tunic(c, p):
    outfit(c, p, (240, 222, 182), (160, 120, 90), (140, 96, 66), sleeve=0.55, hem=50, belt=(176, 120, 80), pants_bot=55)

def L_citizen_dress(c, p):
    b = p['b']; v = p['view']
    c.part(feet(p), cr((176, 96, 80)), dye='shoes')
    c.part(sleeves(p, 0.35, 7, far=True), cr((250, 244, 232)), dye='cloth2')
    c.part(torso_m(p, 1) | skirt_m(p, 43, 55, 4), cr((232, 120, 122)), dye='cloth')
    c.part(sleeves(p, 0.35, 7, far=False), cr((250, 244, 232)), dye='cloth2')
    if v == 'front':
        c.part(rect((19, 45 + b, 29, 53)), cr((252, 248, 238)), dye='cloth2')
        c.part(rect((20, 38 + b, 28, 39 + b)), cr((252, 248, 238)), outline=False, dye='cloth2')
    elif v == 'side': c.part(rect((28, 45 + b, 31, 53)), cr((252, 248, 238)), dye='cloth2')
    else: c.part(rect((19, 44 + b, 29, 45 + b)) | rect((22, 45 + b, 26, 48 + b)), cr((252, 248, 238)), dye='cloth2')

def L_gambeson(c, p):
    outfit(c, p, (236, 110, 112), (110, 100, 128), (150, 100, 70), sleeve=1.0, hem=51, pants_bot=56, boot=True)

def L_plate(c, p, col=STEEL):
    b = p['b']; v = p['view']; R = cr(col)
    for a, bb, far in p['legs']:
        c.part(boots(p, far=far), cr(shade(col, 0.88)) if far else R, dye='metal')
    c.part(torso_m(p, 1, 47) & ~rect((0, 0, 47, 37 + b)), R, dye='metal')
    x0, y0, x1, y1 = p['torso']
    c.part(rect((x0, 46 + b, x1, 47 + b)) & torso_m(p, 1, 47), cr(LEATHER), outline=False)
    if v == 'side': c.part(ell((18, 35 + b, 29, 44 + b)), R, dye='metal')
    else: c.part(ell((11, 35 + b, 21, 44 + b)) | ell((27, 35 + b, 37, 44 + b)), R, dye='metal')
    if v == 'front':  # gold heart emblem
        for (x, y) in [(22, 40), (23, 40), (25, 40), (26, 40), (22, 41), (23, 41), (24, 41), (25, 41), (26, 41), (23, 42), (24, 42), (25, 42), (24, 43)]:
            c.px(x, y + b, GOLD)

def L_winged_helm(c, p, col=STEEL):
    R = cr(col); hx0, hy0, hx1, hy1 = p['head']; v = p['view']
    W = cr((250, 250, 255)); P = cr((246, 120, 130))
    wing = lambda sx, ox: poly([(ox, hy0 + 8), (ox + sx * 9, hy0 - 2), (ox + sx * 8, hy0 + 2), (ox + sx * 10, hy0 + 2), (ox + sx * 7, hy0 + 6), (ox + sx * 8, hy0 + 7), (ox + sx * 2, hy0 + 11)])
    if v == 'side':
        c.part(wing(-1, hx0 + 8), W)
        c.part(ell((hx0 - 5, hy0 - 9, hx0 + 16, hy0 + 3)) & ~rect((0, hy0 + 1, 47, 63)) | ell((hx0 - 6, hy0 - 4, hx0 + 3, hy0 + 8)), P, dye='plume')
        m = ell((hx0 - 2, hy0 - 3, hx1 + 2, hy0 + 18)) & rect((0, 0, 47, hy0 + 9)) | rect((hx0 - 2, hy0 + 4, hx0 + 9, hy1 - 2))
        c.part(m, R, dye='metal')
    else:
        c.part(ell((19, hy0 - 10, 29, hy0 + 2)), P, dye='plume')
        c.part(wing(-1, hx0 + 1) | wing(1, hx1 - 1), W)
        if v == 'front':
            m = ell((hx0 - 2, hy0 - 3, hx1 + 2, hy0 + 18)) & rect((0, 0, 47, hy0 + 9))
            m |= rect((hx0 - 2, hy0 + 5, hx0 + 3, hy1 - 3)) | rect((hx1 - 3, hy0 + 5, hx1 + 2, hy1 - 3))
        else:
            m = ell((hx0 - 2, hy0 - 3, hx1 + 2, hy1))
        c.part(m, R, dye='metal')
        if v == 'front':
            c.part(rect((hx0 + 2, hy0 + 8, hx1 - 2, hy0 + 9)) & m, cr(GOLD), outline=False)

def L_thief_leathers(c, p):
    outfit(c, p, (82, 74, 100), (70, 64, 86), (110, 80, 66), sleeve=1.0, hem=50, pants_bot=56, boot=True)

def L_thief_vest(c, p):
    b = p['b']; v = p['view']; x0, y0, x1, y1 = p['torso']
    c.part(rect((x0, 45 + b, x1, 46 + b)) & torso_m(p, 1, 49), cr((150, 100, 70)), outline=False, dye='leather')
    if v == 'front': c.part(line((19, 38 + b), (29, 45 + b), 2), cr((150, 100, 70)), outline=False, dye='leather')
    if v == 'back': c.part(line((29, 38 + b), (19, 45 + b), 2), cr((150, 100, 70)), outline=False, dye='leather')
    if v != 'back': c.part(rect((x1 - 4, 46 + b, x1 - 1, 49 + b)), cr((176, 120, 80)), dye='leather')

def hood_m(p, point=False):
    hx0, hy0, hx1, hy1 = p['head']; v = p['view']; b = p['b']
    big = ell((hx0 - 3, hy0 - 4, hx1 + 3, hy1 + 2))
    drape = ell((14, 32 + b, 34, 42 + b)) if v != 'side' else ell((15, 32 + b, 31, 42 + b))
    if v == 'front': hole = ell((hx0 + 2, hy0 + 7, hx1 - 2, hy1 + 1))
    elif v == 'side': hole = ell((hx0 + 12, hy0 + 7, hx1 + 5, hy1 + 1))
    else: hole = np.zeros((FH, FW), bool)
    m = big | drape
    if point:
        if v == 'side': m |= poly([(hx0 + 2, hy0 + 2), (hx0 - 7, hy0 + 12), (hx0 + 3, hy0 + 12)])
        elif v == 'back': m |= poly([(20, hy1 - 6), (28, hy1 - 6), (24, hy1 + 6)])
        else: m |= poly([(19, hy0), (29, hy0), (24, hy0 - 6)])
    return m & ~hole, hole

def L_thief_hood(c, p, col=(76, 70, 94)):
    m, hole = hood_m(p)
    c.part(m, cr(col), dye='cloth')
    hx0, hy0, hx1, hy1 = p['head']
    mk = hole & rect((0, hy0 + 18, 47, 63))
    c.part(mk, cr(shade(col, 0.8)), outline=False, dye='cloth')
    if p['view'] != 'back': c.part(rect((0, hy0 + 18, 47, hy0 + 18)) & hole, cr(shade(col, 0.6)), outline=False)

def L_ranger_hood(c, p, col=(122, 182, 102)):
    m, hole = hood_m(p, point=True)
    c.part(m, cr(col), dye='cloth')
    if p['view'] == 'front':  # leaf pin
        c.px(31, p['head'][1] + 22, (160, 220, 110)); c.px(32, p['head'][1] + 21, (160, 220, 110)); c.px(31, p['head'][1] + 21, (90, 150, 70))

def L_ranger_tunic(c, p):
    outfit(c, p, (140, 196, 110), (156, 116, 82), (126, 90, 62), sleeve=1.0, hem=51, belt=(150, 100, 70), pants_bot=56, boot=True)

def L_ranger_cloak(c, p, B, col=(96, 160, 104)):
    b = p['b']; v = p['view']; R = cr(col)
    if v == 'back':
        c.part(rect((29, 32 + b, 33, 46 + b)), cr(LEATHER))  # quiver
        for x in (29, 31, 33): c.px(x, 30 + b, (250, 250, 240)); c.px(x, 31 + b, (246, 140, 140))
        c.part(poly([(15, 37 + b), (33, 37 + b), (36, 54), (12, 54)]), R, dye='cloth')
    elif v == 'front':
        c.part(poly([(15, 37 + b), (33, 37 + b), (36, 54), (12, 54)]), R, behind=B, dye='cloth')
    else:
        c.part(rect((14, 34 + b, 18, 47 + b)), cr(LEATHER), behind=B)
        for y in (32, 33): c.px(15, y + b, (250, 250, 240)); c.px(17, y + b, (246, 140, 140))
        c.part(poly([(19, 37 + b), (25, 37 + b), (19, 54), (11, 54)]), R, behind=B, dye='cloth')

def L_robe(c, p, col, trim, star=False, sleeve_w=8):
    b = p['b']
    c.part(feet(p), cr((150, 110, 90)), dye='shoes')
    c.part(sleeves(p, 0.85, sleeve_w, far=True), cr(shade(col, 0.88)), dye='cloth')
    m = torso_m(p, 1) | skirt_m(p, 40, 56, 4)
    c.part(m, cr(col), dye='cloth')
    c.part(rect((0, 54, 47, 56)) & m, cr(trim), outline=False, dye='trim')
    if star: stars_on(c, m & rect((0, 0, 47, 53)), seed=1)
    sv = sleeves(p, 0.85, sleeve_w, far=False)
    c.part(sv, cr(col), dye='cloth')
    if star: stars_on(c, sv, seed=2)
    x0, y0, x1, y1 = p['torso']
    c.part(rect((x0 + 1, 45 + b, x1 - 1, 46 + b)) & m, cr(trim), outline=False, dye='trim')

def L_stole(c, p, col=GOLD):
    b = p['b']; v = p['view']
    if v == 'front': m = rect((21, 37 + b, 27, 55))
    elif v == 'back': m = ell((15, 34 + b, 33, 42 + b)) & rect((0, 37 + b, 47, 63))
    else: m = rect((26, 37 + b, 29, 55))
    c.part(m, cr(col), dye='trim')
    if v == 'front':
        for (x, y) in [(24, 41), (23, 42), (24, 42), (25, 42), (24, 43), (22, 42), (26, 42), (24, 40), (24, 44)]: c.px(x, y + b, (255, 250, 220))

def L_circlet(c, p, col=GOLD):
    hx0, hy0, hx1, hy1 = p['head']; v = p['view']
    band = rect((hx0 - 1, hy0 + 5, hx1 + 1, hy0 + 6)) & dilate(ell(p['head']))
    c.part(band, cr(col), dye='metal')
    if v == 'front':
        c.part(ell((22, hy0 + 3, 26, hy0 + 8)), cr((120, 200, 255)), dye='gem'); c.px(23, hy0 + 4, WHITE)
        for x in (17, 31): c.px(x, hy0 + 4, (170, 220, 130))
    elif v == 'side': c.part(ell((hx1 - 5, hy0 + 3, hx1 - 2, hy0 + 7)), cr((120, 200, 255)), dye='gem')

def L_wizard_hat(c, p, col=(160, 120, 220)):
    R = cr(col); hx0, hy0, hx1, hy1 = p['head']; v = p['view']; cx = 24 if v != 'side' else 23
    tipdx = 11 if v != 'back' else -11
    if v == 'side': tipdx = -12
    cone = poly([(cx - 9, hy0 + 6), (cx + 9, hy0 + 6), (cx + 4, hy0 - 5), (cx + tipdx, hy0 - 11), (cx - 3, hy0 - 6)])
    brim = ell((hx0 - 6, hy0 + 3, hx1 + 6, hy0 + 12))
    if v == 'front': brim &= ~ell((hx0 + 2, hy0 + 9, hx1 - 2, hy0 + 20))
    c.part(cone, R, dye='cloth'); c.part(brim, R, dye='cloth')
    c.part(rect((cx - 9, hy0 + 4, cx + 9, hy0 + 5)) & dilate(cone), cr(GOLD), outline=False, dye='trim')
    # stars
    Y = (255, 228, 120)
    for (sx, sy) in ([(cx - 3, hy0 - 1), (cx + 4, hy0 + 2)] if v != 'back' else [(cx + 2, hy0 - 1)]):
        c.px(sx, sy, Y); c.px(sx - 1, sy, Y); c.px(sx + 1, sy, Y); c.px(sx, sy - 1, Y); c.px(sx, sy + 1, Y)
    tx, ty = cx + tipdx, hy0 - 11
    c.part(ell((tx - 2, ty - 2, tx + 2, ty + 2)), cr(GOLD), dye='trim')

def L_shop_shirt(c, p):
    outfit(c, p, (246, 240, 226), (140, 110, 96), (120, 84, 62), sleeve=0.5, hem=48, pants_bot=55)

def L_apron(c, p, col=(190, 140, 96)):
    b = p['b']; v = p['view']; R = cr(col)
    if v == 'front':
        c.part(rect((19, 40 + b, 29, 54)) | ell((18, 44 + b, 30, 50 + b)), R, dye='cloth')
        c.part(rect((21, 48 + b, 27, 51 + b)), cr(shade(col, 0.85)), dye='cloth')
        c.part(rect((19, 37 + b, 19, 40 + b)) | rect((29, 37 + b, 29, 40 + b)), cr(shade(col, 0.7)), outline=False)
    elif v == 'back':
        c.part(rect((17, 45 + b, 31, 46 + b)), R, dye='cloth'); c.part(ell((21, 44 + b, 27, 49 + b)), R, dye='cloth')
    else:
        c.part(poly([(27, 40 + b), (31, 42 + b), (32, 54), (27, 54)]), R, dye='cloth')
        c.part(rect((19, 45 + b, 27, 46 + b)), R, outline=False, dye='cloth')

def L_straw_hat(c, p, col=(246, 212, 130)):
    hx0, hy0, hx1, hy1 = p['head']; v = p['view']; R = cr(col)
    brim = ell((hx0 - 7, hy0 + 3, hx1 + 7, hy0 + 13))
    if v == 'front': brim &= ~ell((hx0 + 1, hy0 + 10, hx1 - 1, hy0 + 22))
    crown = ell((hx0 + 2, hy0 - 5, hx1 - 2, hy0 + 10)) & rect((0, 0, 47, hy0 + 7))
    c.part(brim, R, dye='straw'); c.part(crown, R, dye='straw')
    c.part(rect((hx0 + 2, hy0 + 4, hx1 - 2, hy0 + 6)) & crown, cr((236, 112, 110)), outline=False, dye='band')
    for x in range(hx0 - 5, hx1 + 6, 3):  # weave flecks
        c.px(x, hy0 + 9, R[2])

# ---- held ----
def hl(p, back, fwd, hand=None):
    hx, hy = hand or p['hand']; dx, dy = p['hold']
    n = (dx * dx + dy * dy) ** .5; dx, dy = dx / n, dy / n
    return (hx - dx * back, hy - dy * back), (hx + dx * fwd, hy + dy * fwd), (dx, dy)

def held_behind(p, B): return B if p['view'] == 'back' else None

def H_sword(c, p, B, L=13):
    bh = held_behind(p, B)
    a, e, (dx, dy) = hl(p, 2, L)
    c.part(line(p['hand'], e, 3), cr((226, 236, 250)), behind=bh, dye='metal')
    hx, hy = p['hand']
    c.part(line((hx - dy * 3 + dx * 2, hy + dx * 3 + dy * 2), (hx + dy * 3 + dx * 2, hy - dx * 3 + dy * 2), 2), cr(GOLD), behind=bh)
    c.part(line(p['hand'], a, 2), cr(LEATHER), behind=bh)
    c.part(hand_m(p['hand']), cr(LEATHER), behind=bh, outline=False) if False else None

def shield(c, p, B):
    ox, oy = p['off']; v = p['view']
    if v == 'side':
        m = ell((ox + 1, oy - 7, ox + 9, oy + 6)); c.part(m, cr((200, 140, 90)), behind=B, dye='wood'); return
    m = ell((ox - 6, oy - 6, ox + 6, oy + 6))
    bh = B if v == 'back' else None
    c.part(m, cr(STEEL), behind=bh, dye='metal')
    c.part(ell((ox - 4, oy - 4, ox + 4, oy + 4)), cr((200, 140, 90)), behind=bh, outline=False, dye='wood')
    c.part(ell((ox - 1, oy - 1, ox + 1, oy + 1)), cr(GOLD), behind=bh, outline=False)

def H_sword_shield(c, p, B):
    shield(c, p, B); H_sword(c, p, B)

def H_daggers(c, p, B):
    bh = held_behind(p, B)
    a, e, _ = hl(p, 1, 8)
    c.part(line(p['hand'], e, 2), cr((226, 236, 250)), behind=bh, dye='metal'); c.part(line(p['hand'], a, 2), cr((90, 70, 70)), behind=bh)
    ox, oy = p['off']; dx = -0.3 if p['view'] == 'front' else 0.3
    if p['view'] == 'side': c.part(line((ox, oy), (ox + 7, oy + 3), 2), cr((226, 236, 250)), behind=B, dye='metal')
    else: c.part(line((ox, oy), (ox + dx * 8, oy + 7), 2), cr((226, 236, 250)), behind=bh, dye='metal')

def H_staff(c, p, B, orb=(140, 200, 255), gold=False):
    bh = held_behind(p, B); hx, hy = p['hand']
    if p['hold'][1] < 0: top = (hx + 3 * (1 if p['hold'][0] > 0 else -1), hy - 13); bot = (hx - 2, hy + 9)
    else: top = (hx + 1, hy - 19); bot = (hx, hy + 11)
    c.part(line(bot, top, 2), cr(GOLD if gold else WOOD), behind=bh)
    if gold:
        ring = ell((top[0] - 4, top[1] - 5, top[0] + 4, top[1] + 3)) & ~ell((top[0] - 2, top[1] - 3, top[0] + 2, top[1] + 1))
        c.part(ring, cr(GOLD), behind=bh, dye='metal'); c.part(ell((top[0] - 1, top[1] - 2, top[0] + 1, top[1])), cr((255, 240, 200)), behind=bh, outline=False)
    else:
        c.part(ell((top[0] - 3, top[1] - 4, top[0] + 3, top[1] + 2)), cr(orb), behind=bh, dye='gem')
        if p['view'] != 'back': c.px(top[0] - 1, top[1] - 2, WHITE); c.px(top[0] + 4, top[1] - 5, (255, 230, 140)); c.px(top[0] - 4, top[1] + 1, (255, 190, 230))

def H_mace(c, p, B):
    bh = held_behind(p, B); a, e, _ = hl(p, 1, 9)
    c.part(line(p['hand'], e, 2), cr(WOOD), behind=bh)
    c.part(ell((e[0] - 3, e[1] - 3, e[0] + 3, e[1] + 3)), cr(GOLD), behind=bh, dye='metal')

def H_bow(c, p, B, col=(206, 150, 96)):
    hx, hy = p['hand']; v = p['view']; W = cr(col); S = cr((250, 246, 230))
    if v == 'side' and p['f'] == 'act':  # clean draw: bow forward, string pulled to off hand
        bx = hx + 1; ox, oy = p['off']
        c.part(line((bx - 3, hy - 11), (bx + 2, hy - 5), 2) | line((bx + 2, hy - 5), (bx + 2, hy + 5), 2) | line((bx + 2, hy + 5), (bx - 3, hy + 11), 2), W, dye='wood')
        c.part(line((bx - 3, hy - 10), (ox, oy), 1) | line((ox, oy), (bx - 3, hy + 10), 1), S, outline=False)
        c.part(line((ox, oy), (bx + 7, oy), 1), cr((210, 200, 220)), outline=False)
        for (x, y) in [(bx + 8, oy), (bx + 7, oy - 1), (bx + 7, oy + 1)]: c.px(x, y, (240, 240, 250))
        c.px(ox - 1, oy - 1, (246, 140, 140)); c.px(ox - 1, oy + 1, (246, 140, 140))
        return
    bh = held_behind(p, B) if v == 'back' else (B if v == 'side' and False else None)
    if p['f'] == 'act':  # front/back: bow raised up overhead-forward
        c.part(line((hx - 8, hy + 2), (hx - 4, hy - 2), 2) | line((hx - 4, hy - 2), (hx + 4, hy - 2), 2) | line((hx + 4, hy - 2), (hx + 8, hy + 2), 2), W, behind=bh, dye='wood')
        c.part(line((hx - 7, hy + 2), (hx + 7, hy + 2), 1), S, behind=bh, outline=False)
        return
    c.part(line((hx, hy - 11), (hx + 3, hy - 5), 2) | line((hx + 3, hy - 5), (hx + 3, hy + 5), 2) | line((hx + 3, hy + 5), (hx, hy + 11), 2), W, behind=bh, dye='wood')
    c.part(line((hx, hy - 10), (hx, hy + 10), 1), S, behind=bh, outline=False)

def H_pouch(c, p, B):
    bh = held_behind(p, B); hx, hy = p['hand']
    if p['f'] == 'act':
        c.part(ell((hx - 3, hy - 3, hx + 3, hy + 3)), cr(GOLD), behind=bh, dye='metal'); c.px(hx - 1, hy - 1, WHITE)
        for (x, y) in [(hx - 6, hy - 5), (hx + 5, hy - 6), (hx - 7, hy + 2)]: c.px(x, y, (255, 240, 150))
        return
    c.part(ell((hx - 4, hy, hx + 4, hy + 8)), cr((206, 156, 100)), behind=bh, dye='leather')
    c.part(rect((hx - 1, hy - 1, hx + 1, hy)), cr(GOLD), behind=bh, outline=False)
    if p['view'] != 'back': c.part(ell((hx + 2, hy + 5, hx + 6, hy + 9)), cr(GOLD), dye='metal')

def H_potion(c, p, B, col=(206, 140, 246)):
    bh = held_behind(p, B); hx, hy = p['hand']; oy = -2 if p['f'] == 'act' else 1
    c.part(ell((hx - 4, hy + oy - 1, hx + 4, hy + oy + 7)), cr(col), behind=bh, dye='liquid')
    c.part(rect((hx - 1, hy + oy - 4, hx + 1, hy + oy - 1)), cr((220, 236, 246)), behind=bh)
    c.part(rect((hx - 1, hy + oy - 5, hx + 1, hy + oy - 5)), cr(WOOD), behind=bh, outline=False)
    if p['view'] != 'back': c.px(hx - 2, hy + oy + 1, WHITE); c.px(hx - 2, hy + oy + 2, WHITE)

def H_bread(c, p, B):
    bh = held_behind(p, B); hx, hy = p['hand']; up = p['f'] == 'act'
    m = line((hx - 2, hy + (2 if not up else -3)), (hx + 4, hy + (8 if not up else -8)), 5)
    c.part(m, cr((232, 170, 96)), behind=bh, dye='bread')
    if p['view'] != 'back': c.px(hx, hy + (4 if not up else -5), (255, 226, 160)); c.px(hx + 2, hy + (6 if not up else -7), (255, 226, 160))

def H_basket(c, p, B):
    bh = held_behind(p, B); hx, hy = p['hand']; oy = -4 if p['f'] == 'act' else 2
    c.part(ell((hx - 5, hy + oy - 3, hx + 5, hy + oy + 3)) & rect((0, hy + oy - 3, 47, hy + oy - 1)) | ell((hx - 5, hy + oy - 2, hx + 5, hy + oy + 8)) & rect((0, hy + oy, 47, 63)), cr((214, 160, 100)), behind=bh, dye='wood')
    for (x, col) in [(hx - 2, (250, 140, 170)), (hx + 2, (255, 220, 120))]:
        c.px(x, hy + oy - 1, col)
    c.part(line((hx - 4, hy + oy), (hx, hy + oy - 6), 1) | line((hx, hy + oy - 6), (hx + 4, hy + oy), 1), cr((190, 130, 80)), behind=bh, outline=False)

# ---- accessories ----
def A_scarf(c, p, col=(240, 120, 128)):
    b = p['b']; v = p['view']; R = cr(col)
    c.part(ell((17, 34 + b, 31, 40 + b)), R, dye='cloth')
    if v == 'front': c.part(rect((26, 38 + b, 29, 45 + b)), R, dye='cloth')
    elif v == 'back': c.part(rect((19, 38 + b, 22, 45 + b)), R, dye='cloth')
    else: c.part(poly([(19, 37 + b), (21, 37 + b), (17, 45 + b), (14, 44 + b)]), R, dye='cloth')
    for x in range(18, 31, 3): c.px(x, 37 + b, R[0])

def A_flower(c, p, col=(255, 150, 190)):
    hx0, hy0, hx1, hy1 = p['head']; v = p['view']
    if v == 'back': x, y = hx0 + 4, hy0 + 6
    elif v == 'side': x, y = hx0 + 6, hy0 + 5
    else: x, y = hx1 - 4, hy0 + 5
    m = ell((x - 3, y - 1, x - 1, y + 1)) | ell((x + 1, y - 1, x + 3, y + 1)) | ell((x - 1, y - 3, x + 1, y - 1)) | ell((x - 1, y + 1, x + 1, y + 3))
    c.part(m, cr(col), dye='petal'); c.px(x, y, (255, 226, 110))

def A_glasses(c, p):
    hx0, hy0, hx1, hy1 = p['head']; v = p['view']; ey = hy0 + 11; K = (110, 76, 60)
    if v == 'back':
        c.part(rect((hx0 - 1, ey + 1, hx0, ey + 1)) | rect((hx1, ey + 1, hx1 + 1, ey + 1)), cr(K), outline=False); return
    rings = []
    if v == 'front': rings = [(16, ey, 22, ey + 7), (26, ey, 32, ey + 7)]
    else: rings = [(28, ey, 33, ey + 7)]
    for r in rings:
        o = ell(r) & ~ell((r[0] + 1, r[1] + 1, r[2] - 1, r[3] - 1))
        c.part(o, cr(K), outline=False)
    if v == 'front':
        c.part(rect((22, ey + 2, 26, ey + 2)), cr(K), outline=False)
        c.part(rect((hx0, ey + 2, 16, ey + 2)) | rect((32, ey + 2, hx1, ey + 2)), cr(K), outline=False)
    else: c.part(rect((hx0 + 10, ey + 2, 28, ey + 2)), cr(K), outline=False)

def A_star_pin(c, p, col=(255, 222, 110)):
    b = p['b']; v = p['view']
    if v == 'back': return
    x, y = (20, 41 + b) if v == 'front' else (27, 41 + b)
    m = rect((x, y - 2, x, y + 2)) | rect((x - 2, y, x + 2, y)) | rect((x - 1, y - 1, x + 1, y + 1))
    c.part(m, cr(col), dye='metal'); c.px(x, y, WHITE)

# id: (slot, name, fn(c,p,B))
LAYERS = {
 'uw_briefs':        ('underwear', 'Briefs', lambda c, p, B: L_underwear(c, p, 'briefs', (150, 170, 226))),
 'uw_shorts':        ('underwear', 'Shorts', lambda c, p, B: L_underwear(c, p, 'shorts', (150, 170, 226))),
 'uw_sports':        ('underwear', 'Shorts + sports top', lambda c, p, B: L_underwear(c, p, 'sports', (186, 160, 230))),
 'citizen_tunic':    ('clothes', 'Citizen tunic & pants', lambda c, p, B: L_citizen_tunic(c, p)),
 'citizen_dress':    ('clothes', 'Citizen dress & apron', lambda c, p, B: L_citizen_dress(c, p)),
 'warrior_gambeson': ('clothes', 'Warrior tunic', lambda c, p, B: L_gambeson(c, p)),
 'thief_leathers':   ('clothes', 'Thief blacks', lambda c, p, B: L_thief_leathers(c, p)),
 'wizard_robe':      ('clothes', 'Wizard star robe', lambda c, p, B: L_robe(c, p, (164, 124, 226), GOLD, star=True)),
 'cleric_vestments': ('clothes', 'Cleric white robes', lambda c, p, B: L_robe(c, p, (246, 246, 252), GOLD, sleeve_w=7)),
 'ranger_tunic':     ('clothes', 'Ranger tunic', lambda c, p, B: L_ranger_tunic(c, p)),
 'shop_shirt':       ('clothes', 'Shop shirt & slacks', lambda c, p, B: L_shop_shirt(c, p)),
 'warrior_plate':    ('armor', 'Warrior plate', lambda c, p, B: L_plate(c, p)),
 'thief_vest':       ('armor', 'Thief straps & belt', lambda c, p, B: L_thief_vest(c, p)),
 'cleric_stole':     ('outer', 'Cleric gold stole', lambda c, p, B: L_stole(c, p)),
 'ranger_cloak':     ('outer', 'Ranger cloak & quiver', lambda c, p, B: L_ranger_cloak(c, p, B)),
 'shop_apron':       ('outer', 'Shop apron', lambda c, p, B: L_apron(c, p)),
 'warrior_helm':     ('hat', 'Winged helm', lambda c, p, B: L_winged_helm(c, p)),
 'thief_hood':       ('hat', 'Thief hood & mask', lambda c, p, B: L_thief_hood(c, p)),
 'wizard_hat':       ('hat', 'Wizard star hat', lambda c, p, B: L_wizard_hat(c, p)),
 'cleric_circlet':   ('hat', 'Cleric circlet', lambda c, p, B: L_circlet(c, p)),
 'ranger_hood':      ('hat', 'Ranger hood', lambda c, p, B: L_ranger_hood(c, p)),
 'straw_hat':        ('hat', 'Straw hat', lambda c, p, B: L_straw_hat(c, p)),
 'sword':            ('held', 'Sword', lambda c, p, B: H_sword(c, p, B)),
 'sword_shield':     ('held', 'Sword & shield', lambda c, p, B: H_sword_shield(c, p, B)),
 'daggers':          ('held', 'Twin daggers', lambda c, p, B: H_daggers(c, p, B)),
 'staff':            ('held', 'Orb staff', lambda c, p, B: H_staff(c, p, B)),
 'cleric_staff':     ('held', 'Sun staff', lambda c, p, B: H_staff(c, p, B, gold=True)),
 'mace':             ('held', 'Cleric mace', lambda c, p, B: H_mace(c, p, B)),
 'bow':              ('held', 'Bow', lambda c, p, B: H_bow(c, p, B)),
 'coin_pouch':       ('held', 'Coin pouch', lambda c, p, B: H_pouch(c, p, B)),
 'potion':           ('held', 'Potion', lambda c, p, B: H_potion(c, p, B)),
 'bread':            ('held', 'Bread loaf', lambda c, p, B: H_bread(c, p, B)),
 'basket':           ('held', 'Flower basket', lambda c, p, B: H_basket(c, p, B)),
 'scarf':            ('accessories', 'Scarf', lambda c, p, B: A_scarf(c, p)),
 'flower_clip':      ('accessories', 'Flower clip', lambda c, p, B: A_flower(c, p)),
 'glasses':          ('accessories', 'Round glasses', lambda c, p, B: A_glasses(c, p)),
 'star_pin':         ('accessories', 'Star pin', lambda c, p, B: A_star_pin(c, p)),
}
SLOTS = ['body', 'underwear', 'clothes', 'armor', 'outer', 'hat', 'held', 'accessories']
CLASSES = {
 'warrior':    {'male': (['warrior_gambeson', 'warrior_plate', 'warrior_helm', 'sword_shield'], 'short'), 'female': (['warrior_gambeson', 'warrior_plate', 'sword_shield'], 'ponytail')},
 'ranger':     {'male': (['ranger_tunic', 'ranger_cloak', 'ranger_hood', 'bow'], 'short'), 'female': (['ranger_tunic', 'ranger_cloak', 'ranger_hood', 'bow'], 'long')},
 'wizard':     {'male': (['wizard_robe', 'wizard_hat', 'staff'], 'spiky'), 'female': (['wizard_robe', 'wizard_hat', 'staff'], 'long')},
 'cleric':     {'male': (['cleric_vestments', 'cleric_stole', 'cleric_circlet', 'mace'], 'short'), 'female': (['cleric_vestments', 'cleric_stole', 'cleric_circlet', 'cleric_staff'], 'long')},
 'thief':      {'male': (['thief_leathers', 'thief_vest', 'thief_hood', 'daggers'], 'short'), 'female': (['thief_leathers', 'thief_vest', 'thief_hood', 'daggers'], 'ponytail')},
 'shop_owner': {'male': (['shop_shirt', 'shop_apron', 'potion'], 'short'), 'female': (['shop_shirt', 'shop_apron', 'coin_pouch'], 'buns')},
 'citizen':    {'male': (['citizen_tunic', 'straw_hat', 'bread'], 'spiky'), 'female': (['citizen_dress', 'basket', 'flower_clip'], 'bob')},
}

def flip(arr): return arr[:, ::-1].copy()

def render_layer_sheet(fn, fem=False):
    sheet = np.zeros((FH * 6, FW * 4, 4), np.uint8); dyes = {}
    for col, row, d, f in cells():
        dd = 'right' if d == 'left' else d
        p = pose(dd, f)
        c = Canvas(FW, FH)
        B = dilate(body_mask(p))
        fn(c, p, B, fem)
        for k, v in c.dyes.items():
            L = dyes.setdefault(k, [])
            for x in v:
                if x not in L: L.append(x)
        a = c.a if d != 'left' else flip(c.a)
        sheet[row * FH:(row + 1) * FH, col * FW:(col + 1) * FW] = a
    return sheet, dyes
