import sys; sys.path.insert(0, '/workspace/work/sprites-blitz/_src')
from common import *
FW, FH = 48, 64
DIRS = ['down', 'up', 'left', 'right']
# sheet: 4 cols x 6 rows. rows 0-3 walk (3 frames) down/up/left/right; row 4 idle (4 dirs); row 5 action (4 dirs)
def cells():
    out = []
    for r, d in enumerate(DIRS):
        for c, f in enumerate(['w1', 'w2', 'w3']): out.append((c, r, d, f))
    for c, d in enumerate(DIRS): out.append((c, 4, d, 'idle'))
    for c, d in enumerate(DIRS): out.append((c, 5, d, 'act'))
    return out

def pose(d, f):
    b = 1 if f in ('w1', 'w3') else 0
    if d in ('down', 'up'):
        p = dict(view='front' if d == 'down' else 'back', b=b)
        p['head'] = (16, 6 + b, 32, 22 + b)
        p['torso'] = [(17, 24 + b), (31, 24 + b), (29, 38 + b), (19, 38 + b)]
        p['hips'] = (18, 37 + b, 30, 42 + b)
        fl = 55 if f == 'w1' else 57; fr = 55 if f == 'w3' else 57
        p['legs'] = [((21, 41 + b), (21, fl), False), ((27, 41 + b), (27, fr), False)]
        hl, hr = (16, 40 + b), (32, 40 + b)
        if f == 'w1': hl, hr = (17, 38 + b), (32, 41 + b)
        if f == 'w3': hl, hr = (16, 41 + b), (31, 38 + b)
        if f == 'act': hr = (36, 13)
        p['arms'] = [((17, 26 + b), hl, False), ((31, 26 + b), hr, False)]
        p['hand'] = hr
        p['hold'] = (0.25, -1.0) if f == 'act' else (0.15, 1.0)
    else:
        p = dict(view='side', b=b)
        p['head'] = (17, 6 + b, 33, 22 + b)
        p['torso'] = [(20, 24 + b), (29, 24 + b), (28, 38 + b), (21, 38 + b)]
        p['hips'] = (20, 37 + b, 29, 42 + b)
        nf, ff = {'w1': (29, 19), 'w3': (19, 29), 'w2': (25, 23)}.get(f, (25, 23))
        p['legs'] = [((24, 41 + b), (ff, 57), True), ((25, 41 + b), (nf, 57), False)]
        nh = {'w1': (20, 38 + b), 'w3': (29, 38 + b), 'w2': (25, 40 + b), 'act': (37, 28)}.get(f, (25, 40 + b))
        fh = {'w1': (30, 37 + b), 'w3': (20, 37 + b)}.get(f, (24, 39 + b))
        p['arms'] = [((25, 27 + b), fh, True), ((24, 27 + b), nh, False)]
        p['hand'] = nh
        p['hold'] = (1.0, -0.15) if f == 'act' else (0.35, 1.0)
    return p

def body_mask(p, fem=False):
    m = ell(p['head']) | poly(p['torso']) | rect(p['hips'])
    for a, bb, _ in p['legs']: m |= line(a, bb, 5)
    for a, bb, _ in p['arms']: m |= line(a, bb, 4)
    return m

# ---------- palettes ----------
SKINS = {'light': (240, 196, 160), 'medium': (204, 146, 98), 'tan': (170, 112, 70), 'deep': (112, 70, 46)}
HAIRS = {'brown': (112, 72, 40), 'black': (44, 38, 52), 'auburn': (168, 64, 36), 'blond': (226, 184, 90)}
INK = (38, 24, 34)

def draw_body(c, p, fem, skin=SKINS['medium'], hair=HAIRS['brown']):
    S = ramp(skin); Sd = ramp(shade(skin, 0.8)); Hr = ramp(hair); Hd = ramp(shade(hair, 0.8))
    v = p['view']; b = p['b']; hx0, hy0, hx1, hy1 = p['head']
    if fem and v == 'front':  # long hair behind shoulders
        c.part(rect((15, 12 + b, 33, 30 + b)), Hd, dye='hair')
    for (a, bb, far) in p['legs']:
        if far: c.part(line(a, bb, 5), Sd, dye='skin')
    for (a, bb, far) in p['arms']:
        if far: c.part(line(a, bb, 4), Sd, dye='skin')
    tor = poly(p['torso']) if not fem else poly([(18, 24 + b), (30, 24 + b), (28, 38 + b), (20, 38 + b)]) if v != 'side' else poly(p['torso'])
    c.part(tor | rect(p['hips']) | rect((22, 20 + b, 26, 25 + b)), S, dye='skin')
    for (a, bb, far) in p['legs']:
        if not far:
            c.part(line(a, bb, 5), S, dye='skin')
    for (a, bb, far) in p['legs']:  # feet
        fx, fy = bb
        fm = rect((fx - 3, fy, fx + 2, fy + 2)) if v != 'side' else rect((fx - 2, fy, fx + 3, fy + 2))
        c.part(fm, Sd if far else S, dye='skin')
    c.part(ell(p['head']), S, dye='skin')
    # hair
    if v == 'front':
        h = ell((hx0 - 1, hy0 - 1, hx1 + 1, hy0 + 11)) & ~rect((hx0 + 3, hy0 + 7, hx1 - 3, hy1))
        h |= rect((hx0 - 1, hy0 + 4, hx0 + 1, hy0 + (16 if fem else 10))) | rect((hx1 - 1, hy0 + 4, hx1 + 1, hy0 + (16 if fem else 10)))
        c.part(h, Hr, dye='hair')
        ey = hy0 + 10
        for ex in (20, 27):
            c.px(ex, ey, INK); c.px(ex, ey + 1, INK); c.px(ex + 1, ey, (250, 250, 250)); c.px(ex + 1, ey + 1, INK)
        c.px(24, hy0 + 14, S[3])
        if fem:
            c.px(20, ey - 1, INK); c.px(28, ey - 1, INK)
    elif v == 'back':
        h = ell((hx0 - 1, hy0 - 1, hx1 + 1, hy1 - 2))
        if fem: h |= rect((hx0, hy0 + 8, hx1, hy1 + 9))
        c.part(h, Hr, dye='hair')
    else:
        h = ell((hx0 - 1, hy0 - 1, hx1 + 1, hy0 + 10)) | rect((hx0 - 1, hy0 + 3, hx0 + 7, hy0 + 12))
        h &= ~rect((hx0 + 10, hy0 + 6, hx1 + 2, hy1))
        if fem: h |= rect((hx0 - 1, hy0 + 6, hx0 + 4, hy1 + 7))
        c.part(h, Hr, dye='hair')
        ex = hx1 - 4; ey = hy0 + 10
        c.px(ex, ey, INK); c.px(ex, ey + 1, INK); c.px(ex - 1, ey, (250, 250, 250))
        c.px(hx0 + 7, hy0 + 11, S[3]); c.px(hx0 + 7, hy0 + 12, S[3])  # ear
    for (a, bb, far) in p['arms']:
        if not far: c.part(line(a, bb, 4), S, dye='skin')

def legs_mask(p, top_off=0, bot=None, w=6, near_only=False, far_only=False):
    m = np.zeros((FH, FW), bool)
    for a, bb, far in p['legs']:
        if near_only and far: continue
        if far_only and not far: continue
        end = bb if bot is None else (bb[0] * 0 + a[0] + (bb[0] - a[0]) * (bot - a[1]) / max(1, bb[1] - a[1]), bot)
        m |= line((a[0], a[1] + top_off), end, w)
    return m

def arm_mask(p, frac=1.0, w=6, far=None):
    m = np.zeros((FH, FW), bool)
    for a, bb, isfar in p['arms']:
        if far is not None and isfar != far: continue
        e = (a[0] + (bb[0] - a[0]) * frac, a[1] + (bb[1] - a[1]) * frac)
        m |= line(a, e, w)
    return m

def feet_mask(p, grow=1, far=None):
    m = np.zeros((FH, FW), bool)
    for a, bb, isfar in p['legs']:
        if far is not None and isfar != far: continue
        fx, fy = bb
        if p['view'] == 'side': m |= rect((fx - 2 - grow, fy - 2, fx + 3 + grow, fy + 2))
        else: m |= rect((fx - 3 - grow, fy - 2, fx + 2 + grow, fy + 2))
    return m

def torso_mask(p, grow=1, bot=None):
    t = poly(p['torso'])
    for _ in range(grow): t = dilate(t)
    if bot is not None:
        x0, y0, x1, y1 = p['hips']; t |= rect((x0 - grow, y0 - 2, x1 + grow, bot + p['b']))
    return t

def robe_mask(p, hem=56, flare=4):
    b = p['b']
    if p['view'] == 'side':
        xs = [bb[0] for _, bb, _ in p['legs']]
        return poly([(20, 24 + b), (29, 24 + b), (max(xs) + 4, hem), (min(xs) - 3, hem)]) | dilate(poly(p['torso']))
    return poly([(17, 24 + b), (31, 24 + b), (31 + flare, hem), (17 - flare, hem)]) | dilate(poly(p['torso']))

def draw_far_then_near(c, p, fn):
    pass

# ---------- garments ----------
def L_underwear(c, p, style, col):
    R = ramp(col); b = p['b']
    x0, y0, x1, y1 = p['hips']
    m = rect((x0, y0, x1, y1 + 1))
    if style in ('shorts', 'sports'):
        m |= legs_mask(p, bot=47 + b, w=6)
    else:
        m |= legs_mask(p, bot=44 + b, w=6)
    c.part(m, R, dye='cloth')
    if style == 'sports':
        if p['view'] == 'side': top = rect((20, 27 + b, 29, 32 + b))
        else: top = rect((18, 27 + b, 30, 32 + b))
        top &= dilate(poly(p['torso']))
        c.part(top, R, dye='cloth')

def L_tunic(c, p, col, pants, shoes, skirt=46, sleeve=0.55, belt=(92, 60, 36)):
    b = p['b']
    c.part(legs_mask(p, bot=55, w=6, far_only=True), ramp(shade(pants, 0.85)), dye='pants')
    for a, bb, far in p['legs']:
        if not far: c.part(line(a, (bb[0], 55), 6), ramp(pants), dye='pants')
    c.part(feet_mask(p), ramp(shoes))
    c.part(arm_mask(p, sleeve, 6, far=True), ramp(shade(col, 0.85)), dye='cloth')
    c.part(torso_mask(p, 1, skirt), ramp(col), dye='cloth')
    c.part(arm_mask(p, sleeve, 6, far=False), ramp(col), dye='cloth')
    x0, y0, x1, y1 = p['hips']
    if belt: c.part(rect((x0 - 1, y0, x1 + 1, y0 + 1)), ramp(belt), outline=False)

def L_robe(c, p, col, trim, sleeve_w=8):
    c.part(arm_mask(p, 0.8, sleeve_w, far=True), ramp(shade(col, 0.85)), dye='cloth')
    c.part(robe_mask(p), ramp(col), dye='cloth')
    hem = rect((0, 54, 47, 56)) & robe_mask(p)
    c.part(hem, ramp(trim), outline=False, dye='trim')
    c.part(arm_mask(p, 0.8, sleeve_w, far=False), ramp(col), dye='cloth')
    x0, y0, x1, y1 = p['hips']
    c.part(rect((x0, y0 - 1, x1, y0)) & robe_mask(p), ramp(trim), outline=False, dye='trim')

STEEL = (150, 160, 182); GOLD = (222, 176, 60); LEATHER = (110, 72, 44)

def L_warrior_armor(c, p, col=STEEL):
    R = ramp(col); b = p['b']; v = p['view']
    for a, bb, far in p['legs']:
        c.part((line(a, bb, 6) & rect((0, 48, 47, 63))) | rect((bb[0] - 3 - (0 if p['view'] == 'side' else 1), bb[1] - 2, bb[0] + 3, bb[1] + 2)), ramp(shade(col, .85)) if far else R, dye='metal')
    c.part(torso_mask(p, 1, 45) & ~rect((0, 0, 47, 24 + b)), R, dye='metal')
    x0, y0, x1, y1 = p['hips']
    c.part(rect((x0 - 1, y0 - 1, x1 + 1, y0 + 1)), ramp(LEATHER), outline=False)
    if v == 'side':
        c.part(ell((19, 22 + b, 30, 31 + b)), R, dye='metal')
    else:
        c.part(ell((12, 22 + b, 21, 31 + b)) | ell((27, 22 + b, 36, 31 + b)), R, dye='metal')
    for a, bb, far in p['arms']:
        if not far: c.part(ell((bb[0] - 3, bb[1] - 3, bb[0] + 3, bb[1] + 2)), R, dye='metal')
    if v == 'front':
        c.part(rect((23, 27 + b, 25, 35 + b)), ramp(GOLD), outline=False)

def L_helm(c, p, col=STEEL):
    R = ramp(col); hx0, hy0, hx1, hy1 = p['head']; v = p['view']
    if v == 'front':
        m = ell((hx0 - 2, hy0 - 3, hx1 + 2, hy0 + 12)) | rect((hx0 - 2, hy0 + 5, hx0 + 2, hy1)) | rect((hx1 - 2, hy0 + 5, hx1 + 2, hy1))
        m &= ~rect((hx0 + 3, hy0 + 9, hx1 - 3, hy1 + 2))
    elif v == 'back':
        m = ell((hx0 - 2, hy0 - 3, hx1 + 2, hy1 + 1))
    else:
        m = ell((hx0 - 2, hy0 - 3, hx1 + 2, hy0 + 12)) | rect((hx0 - 2, hy0 + 4, hx0 + 8, hy1))
        m |= rect((hx1 - 3, hy0 + 8, hx1 - 2, hy0 + 14))
    c.part(m, R, dye='metal')
    plume = ramp((196, 40, 48))
    if v == 'side': c.part(ell((hx0 - 5, hy0 - 6, hx0 + 6, hy0 + 2)), plume, dye='plume')
    else: c.part(rect((22, hy0 - 6, 26, hy0)), plume, dye='plume')

def L_hood(c, p, col, scarf=True):
    R = ramp(col); hx0, hy0, hx1, hy1 = p['head']; v = p['view']; b = p['b']
    drape = poly([(14, 22 + b), (34, 22 + b), (31, 30 + b), (17, 30 + b)]) if v != 'side' else poly([(17, 22 + b), (30, 22 + b), (29, 30 + b), (18, 30 + b)])
    big = ell((hx0 - 3, hy0 - 3, hx1 + 3, hy1 + 2))
    if v == 'front': m = (big | drape) & ~ell((hx0 + 2, hy0 + 4, hx1 - 2, hy1 + 1))
    elif v == 'back': m = big | drape | poly([(24, hy0 - 3), (21, hy1), (27, hy1)])
    else: m = (big | drape | poly([(hx0 - 2, hy0 + 2), (hx0 - 6, hy1 + 4), (hx0 + 3, hy1)])) & ~rect((hx1 - 6, hy0 + 4, hx1 + 4, hy1 + 1))
    c.part(m, R, dye='cloth')
    if scarf and v != 'back':
        sm = rect((hx0 + 2, hy0 + 12, hx1 - 2, hy1 + 1)) if v == 'front' else rect((hx1 - 6, hy0 + 12, hx1 + 1, hy1 + 1))
        c.part(sm, ramp(shade(col, 0.7)), dye='cloth')

def L_thief_leathers(c, p, col=(74, 66, 78)):
    L_tunic(c, p, col, shade(col, 0.75), (60, 42, 30), skirt=43, sleeve=1.0, belt=None)

def L_thief_vest(c, p, col=LEATHER):
    b = p['b']
    c.part(torso_mask(p, 1, 42) & ~rect((0, 0, 47, 25 + b)), ramp(col), dye='leather')
    x0, y0, x1, y1 = p['hips']
    c.part(rect((x0 - 1, y0, x1 + 1, y0 + 1)), ramp((60, 40, 28)), outline=False)
    if p['view'] != 'back': c.part(rect((x1 - 3, y0 + 1, x1, y0 + 4)), ramp((140, 96, 56)))
    for a, bb, far in p['arms']:
        if not far: c.part(line((a[0] + (bb[0] - a[0]) * .6, a[1] + (bb[1] - a[1]) * .6), bb, 6), ramp(col), dye='leather')

def L_wizard_hat(c, p, col):
    R = ramp(col); hx0, hy0, hx1, hy1 = p['head']; v = p['view']
    cx = (hx0 + hx1) // 2
    brim = ell((hx0 - 5, hy0 + 3, hx1 + 5, hy0 + 9))
    cone = poly([(cx - 7, hy0 + 5), (cx + 7, hy0 + 5), (cx + 3, hy0 - 4), (cx + 9 if v != 'side' else cx - 9, hy0 - 6), (cx - 1, hy0 - 4)])
    c.part(cone, R, dye='cloth'); c.part(brim, R, dye='cloth')
    c.part(rect((cx - 7, hy0 + 3, cx + 7, hy0 + 4)) & dilate(cone), ramp(GOLD), outline=False, dye='trim')

def L_circlet(c, p, col=GOLD):
    hx0, hy0, hx1, hy1 = p['head']
    band = rect((hx0 - 1, hy0 + 4, hx1 + 1, hy0 + 5)) & dilate(ell(p['head']))
    if p['view'] == 'front': band = band & ~rect((0, 0, 47, 0))
    c.part(band, ramp(col), outline=True, dye='metal')
    if p['view'] == 'front': c.px(24, hy0 + 4, (90, 200, 255)); c.px(24, hy0 + 5, (40, 120, 220))

def L_stole(c, p, col):
    b = p['b']; v = p['view']
    if v == 'front': m = rect((21, 24 + b, 27, 54))
    elif v == 'back': m = rect((18, 23 + b, 30, 28 + b))
    else: m = rect((25, 24 + b, 28, 54))
    m &= robe_mask(p) | dilate(poly(p['torso']))
    c.part(m, ramp(col), dye='cloth')
    if v == 'front':
        for (x, y) in [(24, 30), (23, 31), (25, 31), (24, 32), (24, 29), (22, 31), (26, 31)]: c.px(x, y + b, (255, 222, 110))

def L_cloak(c, p, col, behind):
    R = ramp(col); b = p['b']; v = p['view']
    if v == 'back':
        m = poly([(16, 23 + b), (32, 23 + b), (36, 56), (12, 56)])
        c.part(m, R, dye='cloth')
        c.part(rect((30, 20 + b, 33, 40 + b)) & ~m | rect((31, 18 + b, 34, 30 + b)), ramp(LEATHER))  # quiver tip
        c.part(rect((31, 16 + b, 31, 18 + b)) | rect((33, 15 + b, 33, 18 + b)), ramp((230, 230, 220)), outline=False)
    elif v == 'front':
        m = poly([(16, 23 + b), (32, 23 + b), (36, 56), (12, 56)])
        c.part(m, R, behind=behind, dye='cloth')
        c.part(poly([(16, 22 + b), (32, 22 + b), (29, 27 + b), (19, 27 + b)]), R, dye='cloth')
        c.part(rect((23, 26 + b, 25, 27 + b)), ramp(GOLD), outline=False)
    else:
        m = poly([(21, 23 + b), (27, 23 + b), (22, 56), (11, 56)])
        c.part(m, R, behind=behind, dye='cloth')
        c.part(poly([(19, 22 + b), (29, 22 + b), (28, 27 + b), (20, 27 + b)]), R, dye='cloth')

def L_apron(c, p, col):
    b = p['b']; v = p['view']; R = ramp(col)
    if v == 'front':
        c.part(rect((19, 28 + b, 29, 52)), R, dye='cloth')
        c.part(rect((21, 41 + b, 27, 45 + b)), ramp(shade(col, 0.8)), dye='cloth')
        c.part(rect((19, 24 + b, 19, 28 + b)) | rect((29, 24 + b, 29, 28 + b)), ramp(shade(col, .7)), outline=False)
    elif v == 'back':
        c.part(rect((18, 37 + b, 30, 38 + b)), R, dye='cloth'); c.part(rect((22, 38 + b, 26, 43 + b)), R, dye='cloth')
    else:
        c.part(poly([(27, 28 + b), (30, 28 + b), (31, 52), (27, 52)]), R, dye='cloth')
        c.part(rect((20, 37 + b, 27, 38 + b)), R, outline=False, dye='cloth')

# held items
def hold_line(p, back, fwd):
    hx, hy = p['hand']; dx, dy = p['hold']
    n = (dx * dx + dy * dy) ** .5; dx, dy = dx / n, dy / n
    return (hx - dx * back, hy - dy * back), (hx + dx * fwd, hy + dy * fwd), (dx, dy)

def H_sword(c, p, col=STEEL):
    a, e, (dx, dy) = hold_line(p, 2, 17)
    c.part(line(p['hand'], e, 2), ramp((214, 222, 236)), dye='metal')
    hx, hy = p['hand']
    c.part(line((hx - dy * 3 + dx * 2, hy + dx * 3 + dy * 2), (hx + dy * 3 + dx * 2, hy - dx * 3 + dy * 2), 2), ramp(GOLD))
    c.part(line(p['hand'], a, 2), ramp(LEATHER))

def H_dagger(c, p):
    a, e, _ = hold_line(p, 1, 9)
    c.part(line(p['hand'], e, 2), ramp((214, 222, 236)), dye='metal'); c.part(line(p['hand'], a, 2), ramp((60, 40, 30)))

def H_staff(c, p, orb=(150, 80, 230)):
    hx, hy = p['hand']
    if p['hold'][1] < 0: top = (hx + 3, hy - 14); bot = (hx - 2, hy + 10)
    else: top = (hx + 1, hy - 22); bot = (hx, hy + 14)
    c.part(line(bot, top, 2), ramp((130, 90, 52)))
    c.part(ell((top[0] - 3, top[1] - 3, top[0] + 3, top[1] + 3)), ramp(orb), dye='gem')
    c.px(top[0] - 1, top[1] - 1, (255, 255, 255))

def H_mace(c, p):
    a, e, _ = hold_line(p, 1, 11)
    c.part(line(p['hand'], e, 2), ramp((130, 90, 52)))
    c.part(ell((e[0] - 3, e[1] - 3, e[0] + 3, e[1] + 3)), ramp(GOLD), dye='metal')

def H_bow(c, p, col=(140, 92, 48)):
    hx, hy = p['hand']; dx, dy = p['hold']
    if p['view'] == 'side' and p['hold'][1] < 0:  # action: bow drawn forward
        bx = hx + 1
        c.part(line((bx - 3, hy - 13), (bx + 2, hy - 6), 2) | line((bx + 2, hy - 6), (bx + 2, hy + 6), 2) | line((bx + 2, hy + 6), (bx - 3, hy + 13), 2), ramp(col), dye='wood')
        c.part(line((bx - 3, hy - 12), (hx - 10, hy), 1) | line((hx - 10, hy), (bx - 3, hy + 12), 1), ramp((236, 232, 214)), outline=False)
        c.part(line((hx - 10, hy), (hx + 8, hy), 1), ramp((200, 200, 210)), outline=False)
        c.px(hx + 9, hy, (230, 230, 240)); c.px(hx + 8, hy - 1, (230, 230, 240)); c.px(hx + 8, hy + 1, (230, 230, 240))
        return
    if dy < 0:  # front/back action: bow raised horizontal
        c.part(line((hx - 12, hy + 2), (hx - 5, hy - 2), 2) | line((hx - 5, hy - 2), (hx + 5, hy - 2), 2) | line((hx + 5, hy - 2), (hx + 12, hy + 2), 2), ramp(col), dye='wood')
        c.part(line((hx - 11, hy + 2), (hx + 11, hy + 2), 1), ramp((236, 232, 214)), outline=False)
        return
    c.part(line((hx, hy - 13), (hx + 3, hy - 6), 2) | line((hx + 3, hy - 6), (hx + 3, hy + 6), 2) | line((hx + 3, hy + 6), (hx, hy + 13), 2), ramp(col), dye='wood')
    c.part(line((hx, hy - 12), (hx, hy + 12), 1), ramp((236, 232, 214)), outline=False)

def H_pouch(c, p):
    hx, hy = p['hand']
    if p['hold'][1] < 0:
        c.part(ell((hx - 3, hy - 3, hx + 3, hy + 3)), ramp(GOLD), dye='metal')
        c.px(hx - 1, hy - 1, (255, 255, 230))
        for (x, y) in [(hx - 6, hy - 5), (hx + 5, hy - 6), (hx - 7, hy + 2)]: c.px(x, y, (255, 240, 140))
        return
    c.part(ell((hx - 3, hy, hx + 3, hy + 7)), ramp((150, 110, 60)), dye='leather')
    c.part(rect((hx - 1, hy - 1, hx + 1, hy)), ramp(GOLD), outline=False)

# ---------- layer table ----------
# id: (slot, name, fn(c,p,behind), presets key)
LAYERS = {
 'uw_briefs':     ('underwear', 'Briefs', lambda c, p, B: L_underwear(c, p, 'briefs', (70, 84, 120))),
 'uw_shorts':     ('underwear', 'Shorts', lambda c, p, B: L_underwear(c, p, 'shorts', (70, 84, 120))),
 'uw_sports':     ('underwear', 'Shorts + sports top', lambda c, p, B: L_underwear(c, p, 'sports', (70, 110, 120))),
 'citizen_tunic': ('clothes', 'Citizen tunic & pants', lambda c, p, B: L_tunic(c, p, (210, 190, 140), (110, 84, 60), (90, 58, 36))),
 'warrior_gambeson': ('clothes', 'Warrior gambeson', lambda c, p, B: L_tunic(c, p, (168, 44, 48), (76, 64, 70), (70, 48, 34), skirt=45, sleeve=1.0)),
 'thief_leathers':('clothes', 'Thief leathers', lambda c, p, B: L_thief_leathers(c, p)),
 'wizard_robe':   ('clothes', 'Wizard robe', lambda c, p, B: L_robe(c, p, (64, 70, 170), GOLD)),
 'cleric_vestments': ('clothes', 'Cleric vestments', lambda c, p, B: L_robe(c, p, (232, 228, 214), GOLD, 7)),
 'ranger_tunic':  ('clothes', 'Ranger tunic', lambda c, p, B: L_tunic(c, p, (92, 120, 64), (100, 78, 52), (78, 52, 34), skirt=46, sleeve=1.0)),
 'shop_shirt':    ('clothes', 'Shop shirt & slacks', lambda c, p, B: L_tunic(c, p, (226, 222, 206), (86, 70, 60), (60, 40, 30), skirt=42, sleeve=0.45)),
 'warrior_plate': ('armor', 'Warrior plate', lambda c, p, B: L_warrior_armor(c, p)),
 'thief_vest':    ('armor', 'Thief leather vest', lambda c, p, B: L_thief_vest(c, p)),
 'cleric_stole':  ('outer', 'Cleric stole', lambda c, p, B: L_stole(c, p, (60, 90, 170))),
 'ranger_cloak':  ('outer', 'Ranger cloak & quiver', lambda c, p, B: L_cloak(c, p, (52, 96, 60), B)),
 'shop_apron':    ('outer', 'Shop apron', lambda c, p, B: L_apron(c, p, (150, 110, 70))),
 'warrior_helm':  ('hat', 'Warrior helm', lambda c, p, B: L_helm(c, p)),
 'thief_hood':    ('hat', 'Thief hood & scarf', lambda c, p, B: L_hood(c, p, (58, 54, 66))),
 'wizard_hat':    ('hat', 'Wizard hat', lambda c, p, B: L_wizard_hat(c, p, (64, 70, 170))),
 'cleric_circlet':('hat', 'Cleric circlet', lambda c, p, B: L_circlet(c, p)),
 'ranger_hood':   ('hat', 'Ranger hood', lambda c, p, B: L_hood(c, p, (52, 96, 60), scarf=False)),
 'sword':         ('held', 'Sword', lambda c, p, B: H_sword(c, p)),
 'daggers':       ('held', 'Dagger', lambda c, p, B: H_dagger(c, p)),
 'staff':         ('held', 'Wizard staff', lambda c, p, B: H_staff(c, p)),
 'mace':          ('held', 'Cleric mace', lambda c, p, B: H_mace(c, p)),
 'bow':           ('held', 'Longbow', lambda c, p, B: H_bow(c, p)),
 'coin_pouch':    ('held', 'Coin pouch', lambda c, p, B: H_pouch(c, p)),
}
CLASSES = {
 'citizen':    ['citizen_tunic'],
 'warrior':    ['warrior_gambeson', 'warrior_plate', 'warrior_helm', 'sword'],
 'thief':      ['thief_leathers', 'thief_vest', 'thief_hood', 'daggers'],
 'wizard':     ['wizard_robe', 'wizard_hat', 'staff'],
 'cleric':     ['cleric_vestments', 'cleric_stole', 'cleric_circlet', 'mace'],
 'ranger':     ['ranger_tunic', 'ranger_cloak', 'ranger_hood', 'bow'],
 'shop_owner': ['shop_shirt', 'shop_apron', 'coin_pouch'],
}
SLOTS = ['body', 'underwear', 'clothes', 'armor', 'outer', 'hat', 'held', 'accessories']

def flip(arr): return arr[:, ::-1].copy()

def render_layer_sheet(fn, fem=False):
    sheet = np.zeros((FH * 6, FW * 4, 4), np.uint8); dyes = {}
    for col, row, d, f in cells():
        dd = 'right' if d == 'left' else d
        p = pose(dd, f)
        c = Canvas(FW, FH)
        B = body_mask(p, fem)
        B = dilate(dilate(B))
        fn(c, p, B, fem)
        for k, v in c.dyes.items():
            L = dyes.setdefault(k, [])
            for x in v:
                if x not in L: L.append(x)
        a = c.a if d != 'left' else flip(c.a)
        sheet[row * FH:(row + 1) * FH, col * FW:(col + 1) * FW] = a
    return sheet, dyes
