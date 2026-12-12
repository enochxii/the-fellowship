"""Build v2 chibi kit: bodies, hair styles, outfit layers, pets & mounts, kit JSON, manifest, preview sheets."""
import sys; sys.path.insert(0, '/workspace/work/sprites-blitz/_src')
from common import *
import chibi as CH, creatures as CR
LD = os.path.join(OUT, 'layers'); os.makedirs(LD, exist_ok=True)
PD = os.path.join(OUT, 'pets'); os.makedirs(PD, exist_ok=True)
PV = os.path.join(OUT, 'previews'); os.makedirs(PV, exist_ok=True)
for f in os.listdir(LD): os.remove(os.path.join(LD, f))
for f in os.listdir(PD): os.remove(os.path.join(PD, f))

def hexc(c): return '#%02x%02x%02x' % tuple(c)
def recolor_map(srcs, hue, sat):
    m = {}
    for c in srcs:
        r, g, b = [x / 255 for x in c]
        h, l, s = colorsys.rgb_to_hls(r, g, b)
        s2 = max(0.0, min(1.0, sat if s > 0.05 else s))
        r, g, b = colorsys.hls_to_rgb(hue, l, s2)
        m[hexc(c)] = hexc((clamp(round(r * 255)), clamp(round(g * 255)), clamp(round(b * 255))))
    return m
# v1 colorway names kept (FCL1 codes keep working), tuned pastel + two new
PRESETS = [('crimson', 0.98, 0.62), ('forest', 0.33, 0.42), ('royal', 0.62, 0.55), ('gold', 0.12, 0.70), ('violet', 0.77, 0.50), ('mint', 0.45, 0.45), ('rose', 0.92, 0.62)]
METAL = [('steel', 0.60, 0.14), ('bronze', 0.08, 0.45), ('mythril', 0.50, 0.38), ('obsidian', 0.75, 0.12), ('gold', 0.12, 0.70)]
SKIP = {'skin'}
def presets_for(dyes):
    out = {}
    for ch, cols in dyes.items():
        if ch in SKIP: continue
        pl = METAL if ch == 'metal' else PRESETS
        out[ch] = {n: recolor_map(cols, h, s) for n, h, s in pl}
    return out
CPRE = [('rose', 0.96, 0.60), ('mint', 0.42, 0.45), ('sky', 0.58, 0.60), ('butter', 0.13, 0.72), ('lilac', 0.75, 0.50), ('shadow', 0.72, 0.14), ('coral', 0.03, 0.70)]
def merged_presets(dyes, skip=()):
    out = {}
    for ch, cols in dyes.items():
        if ch in skip: continue
        for n, h, s in CPRE:
            out.setdefault(n, {}).update(recolor_map(cols, h, s))
    return out

M = load_manifest()
M['style'] = 'v2 chibi cozy-RPG pastel pixel art (big heads, glossy eyes, soft 4-shade ramps, dark tinted outline)'
M['sprites'] = [s for s in M['sprites'] if s['category'] not in ('playable-base', 'playable-class-composite', 'layer', 'hair', 'pet', 'mount', 'pet-part', 'mount-part')]
kit = {"format": "fc-sprite-kit/2", "frame": [CH.FW, CH.FH], "cols": 4, "rows": 6,
       "rowsLayout": ["walk_down", "walk_up", "walk_left", "walk_right", "idle", "action"],
       "walkFrames": 3, "idleCols": CH.DIRS, "actionCols": CH.DIRS, "fps": {"walk": 8, "idle": 2, "action": 6},
       "slots": CH.SLOTS, "skins": list(CH.SKINS), "hairColors": list(CH.HAIRS), "bodies": {}, "layers": {},
       "hairZ": 4.5, "hairDefault": CH.HAIR_DEFAULT, "hairStyles": {}}
sheets = {}
for g, fem in (('male', False), ('female', True)):
    kit['bodies'][g] = {}
    for sk, skc in CH.SKINS.items():
        arr, _ = CH.render_layer_sheet(lambda c, p, B, f: CH.draw_body(c, p, f, skc), fem)
        fn = f'body_{g}_{sk}.png'; Image.fromarray(arr).save(os.path.join(LD, fn)); sheets[('body', g, sk)] = arr
        kit['bodies'][g][sk] = {"file": 'layers/' + fn, "hair": {}}
# hair: exact ramp-to-ramp maps (lightness-true recolors)
src = [CH.cr(CH.HAIR_SRC), CH.cr(shade(CH.HAIR_SRC, 0.86))]
hairmaps = {}
for n, hc in CH.HAIRS.items():
    dst = [CH.cr(hc), CH.cr(shade(hc, 0.86))]
    hairmaps[n] = {hexc(a): hexc(b) for rs, rd in zip(src, dst) for a, b in zip(rs, rd)} if n != 'brown' else {}
for st, name in CH.HAIR_STYLES.items():
    arr, _ = CH.render_layer_sheet(lambda c, p, B, f, st=st: CH.hair_style(c, p, B, st))
    fn = f'hair_{st}.png'; Image.fromarray(arr).save(os.path.join(LD, fn)); sheets[('hair', st)] = arr
    kit['hairStyles'][st] = {"name": name, "file": 'layers/' + fn, "maps": hairmaps}
    add_entry(M, {"name": f"hair_{st}", "category": "hair", "file": f'layers/{fn}', "frame": [48, 64], "frames": 20, "z": 4.5})
for lid, (slot, name, fn) in CH.LAYERS.items():
    arr, dy = CH.render_layer_sheet(lambda c, p, B, f, fn=fn: fn(c, p, B))
    f = f'{lid}.png'; Image.fromarray(arr).save(os.path.join(LD, f)); sheets[lid] = arr
    kit['layers'][lid] = {"slot": slot, "name": name, "z": CH.SLOTS.index(slot), "file": 'layers/' + f,
                          "dyes": {k: [hexc(c) for c in v] for k, v in dy.items()}, "palettes": presets_for(dy)}
    add_entry(M, {"name": lid, "category": "layer", "slot": slot, "z": CH.SLOTS.index(slot), "file": f'layers/{lid}.png',
                  "frame": [48, 64], "frames": 20, "rows": kit['rowsLayout']})

# ---------- creatures ----------
CK = {"format": "fc-creature-kit/1", "cols": CR.COLS, "rows": CR.ROWS, "fps": {"idle": 2, "walk": 6, "action": 6},
      "partOrder": CR.PART_ORDER, "parts": CR.PART_ORDER and {k: v for k, v in CR.PARTS.items()},
      "palettes": [n for n, _, _ in CPRE], "species": {}}
csheets = {}
for sp, P in CR.SPECIES.items():
    arr, dy = CR.render_sheet(sp, CR.draw_body)
    bf = f'pets/{sp}_body.png'; Image.fromarray(arr).save(os.path.join(OUT, bf)); csheets[(sp, 'body')] = arr
    e = {"name": P['name'], "kind": P['kind'], "size": P['S'], "file": bf,
         "palettes": {n: m for n, m in merged_presets({'fur': dy.get('fur', [])}).items()},
         "defaults": P['defaults'], "parts": {}}
    for cat in CR.PART_ORDER:
        e['parts'][cat] = {}
        for pid in CR.PARTS[cat]:
            if pid == 'none': continue
            a2, d2 = CR.render_sheet(sp, lambda c, r, cat=cat, pid=pid: CR.PART_FN[cat](c, r, pid))
            if not (a2[..., 3] > 0).any(): continue
            pf = f'pets/{sp}_{cat}_{pid}.png'; Image.fromarray(a2).save(os.path.join(OUT, pf)); csheets[(sp, cat, pid)] = a2
            e['parts'][cat][pid] = {"file": pf, "palettes": merged_presets(d2)}
    if P['kind'] == 'mount':
        seats = CR.seats(sp)
        e['rider'] = {"seat": seats, "riderFrameOffset": {d: [[x - 24, y - 47] for x, y in L] for d, L in seats.items()},
                      "riderHip": [24, 47], "note": "draw the 48x64 rider frame at mountFrameOrigin + riderFrameOffset, after the mount"}
    CK['species'][sp] = e
    add_entry(M, {"name": sp, "category": P['kind'], "file": bf, "frame": [P['S'], P['S']], "frames": 16,
                  "cols": CR.COLS, "rows": CR.ROWS, "parts": {c: list(e['parts'][c]) for c in CR.PART_ORDER}, "desc": P['name']})
kit['creatures'] = CK
json.dump(kit, open(os.path.join(OUT, 'sprite-kit.json'), 'w'), separators=(',', ':'))

def over(dst, src):
    m = src[..., 3] > 0; dst[m] = src[m]; return dst
def compose(g, sk, ids, hs):
    a = sheets[('body', g, sk)].copy(); hair_done = False
    for lid in sorted(ids, key=lambda i: CH.SLOTS.index(CH.LAYERS[i][0])):
        if not hair_done and CH.SLOTS.index(CH.LAYERS[lid][0]) > 4.5: over(a, sheets[('hair', hs)]); hair_done = True
        over(a, sheets[lid])
    if not hair_done: over(a, sheets[('hair', hs)])
    return a
UW = {'male': 'uw_briefs', 'female': 'uw_sports'}
for g in ('male', 'female'):
    for sk in CH.SKINS:
        a = compose(g, sk, [UW[g]], CH.HAIR_DEFAULT[g])
        n = f'base_{g}_{sk}.png'; Image.fromarray(a).save(os.path.join(OUT, n))
        if sk == 'medium':
            Image.fromarray(a).save(os.path.join(OUT, f'base_{g}.png')); preview(Image.fromarray(a), os.path.join(PV, f'base_{g}_x4.png'))
        add_entry(M, {"name": f"base_{g}_{sk}", "category": "playable-base", "file": n, "frame": [48, 64], "frames": 20,
                      "rows": kit['rowsLayout'], "note": "chibi body + default hair + underwear baked (never nude)"})
comp = {}
for cl, gd in CH.CLASSES.items():
    for g in ('male', 'female'):
        ids, hs = gd[g]
        a = compose(g, 'medium' if g == 'male' else 'light', [UW[g]] + ids, hs); comp[(cl, g)] = a
        n = f'class_{cl}_{g}.png'; Image.fromarray(a).save(os.path.join(OUT, n))
        add_entry(M, {"name": f"class_{cl}_{g}", "category": "playable-class-composite", "file": n, "frame": [48, 64], "frames": 20,
                      "rows": kit['rowsLayout'], "layers": [UW[g]] + ids, "hair": hs})
M['layerOrder'] = {s: i for i, s in enumerate(CH.SLOTS)}; M['layerOrder']['hair'] = 4.5
M['sheetLayout'] = {"cols": 4, "rows": kit['rowsLayout'], "note": "walk rows use cols 0-2; idle/action rows: col = down,up,left,right"}
M['creatureLayout'] = {"cols": CR.COLS, "rows": CR.ROWS, "petFrame": 32, "mountFrame": 64}
save_manifest(M)

BG = (58, 52, 74, 255)
cw, ch = 48 * 4 + 8, 64 * 6 + 8
big = Image.new('RGBA', (cw * len(CH.CLASSES), ch * 2), BG)
for i, cl in enumerate(CH.CLASSES):
    for j, g in enumerate(('male', 'female')):
        big.alpha_composite(Image.fromarray(comp[(cl, g)]), (i * cw + 4, j * ch + 4))
big.save(os.path.join(OUT, 'PLAYABLE-CLASSES.png')); preview(big, os.path.join(OUT, 'PLAYABLE-CLASSES_x4.png'))
ql = Image.new('RGBA', (48 * 14, 64 * 2), BG)
for i, cl in enumerate(CH.CLASSES):
    for j, g in enumerate(('male', 'female')):
        ql.alpha_composite(Image.fromarray(comp[(cl, g)][4 * 64:5 * 64, 0:48]), ((i * 2 + j) * 48, 0))
        ql.alpha_composite(Image.fromarray(comp[(cl, g)][5 * 64:6 * 64, 0:48]), ((i * 2 + j) * 48, 64))
preview(ql, os.path.join(PV, 'quicklook_x4.png'))

# PETS-MOUNTS: each species with defaults composed (16 frames), plus part strip
def ccompose(sp, parts):
    a = csheets[(sp, 'body')].copy()
    for cat in CR.PART_ORDER:
        pid = parts.get(cat, CR.SPECIES[sp]['defaults'][cat])
        if (sp, cat, pid) in csheets: over(a, csheets[(sp, cat, pid)])
    return a
PM = Image.new('RGBA', (8 + 3 * (256 + 8), 8 + (128 + 8) + (256 + 8) + 8 + 136), BG)
for i, sp in enumerate(['starfox', 'wyrm', 'tortoise']):
    PM.alpha_composite(Image.fromarray(ccompose(sp, {})), (8 + i * 264, 8))
for i, sp in enumerate(['griffin', 'stag', 'boar']):
    PM.alpha_composite(Image.fromarray(ccompose(sp, {})), (8 + i * 264, 8 + 136))
# rider demo: warrior female on each mount (down idle + right idle)
y0 = 8 + 136 + 264
for i, sp in enumerate(['griffin', 'stag', 'boar']):
    mo = ccompose(sp, {}); R = CK['species'][sp]['rider']['riderFrameOffset']
    for j, (d, col, prow) in enumerate([('down', 0, 0), ('right', 0, 3)]):
        cnv = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
        ox, oy = 32, 48
        rowi = CR.ROWS.index(d)
        cnv.alpha_composite(Image.fromarray(mo[rowi * 64:(rowi + 1) * 64, 0:64]), (ox, oy))
        rider = comp[('ranger' if i == 1 else 'warrior', 'female' if i != 2 else 'male')]
        pc = {'down': 0, 'up': 1, 'left': 2, 'right': 3}[d]
        fr = Image.fromarray(rider[4 * 64:5 * 64, pc * 48:(pc + 1) * 48])
        dx, dy = R[d][0]
        cnv.alpha_composite(fr, (ox + dx, oy + dy))
        PM.alpha_composite(cnv.crop((0, 8, 128, 128)), (8 + i * 264 + j * 128, y0))
PM.save(os.path.join(OUT, 'PETS-MOUNTS.png')); preview(PM, os.path.join(OUT, 'PETS-MOUNTS_x4.png'))
# parts gallery (idle right frame of each part on its species defaults swapped)
print('ok', len(os.listdir(LD)), 'layer files,', len(os.listdir(PD)), 'pet/mount files')
