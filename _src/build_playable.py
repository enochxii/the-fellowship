import sys; sys.path.insert(0, '/workspace/work/sprites-blitz/_src')
from playable import *
import base64, io
LD = os.path.join(OUT, 'layers'); os.makedirs(LD, exist_ok=True)
PV = os.path.join(OUT, 'previews'); os.makedirs(PV, exist_ok=True)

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
PRESETS = [('crimson', 0.99, 0.55), ('forest', 0.30, 0.38), ('royal', 0.64, 0.50), ('gold', 0.12, 0.62), ('violet', 0.78, 0.45)]
METAL = [('steel', 0.60, 0.12), ('bronze', 0.08, 0.45), ('mythril', 0.50, 0.35), ('obsidian', 0.75, 0.10)]
def presets_for(dyes):
    out = {}
    for ch, cols in dyes.items():
        pl = METAL if ch == 'metal' else PRESETS
        out[ch] = {n: recolor_map(cols, h, s) for n, h, s in pl}
    return out

M = load_manifest()
kit = {"format": "fc-sprite-kit/1", "frame": [FW, FH], "cols": 4, "rows": 6,
       "rowsLayout": ["walk_down", "walk_up", "walk_left", "walk_right", "idle", "action"],
       "walkFrames": 3, "idleCols": DIRS, "actionCols": DIRS, "fps": {"walk": 8, "idle": 2, "action": 6},
       "slots": SLOTS, "skins": list(SKINS), "hairColors": list(HAIRS), "bodies": {}, "layers": {}}
sheets = {}
# bodies
for g, fem in (('male', False), ('female', True)):
    kit['bodies'][g] = {}
    for sk, skc in SKINS.items():
        arr, dy = render_layer_sheet(lambda c, p, B, f: draw_body(c, p, f, skc, HAIRS['brown']), fem)
        fn = f'body_{g}_{sk}.png'; Image.fromarray(arr).save(os.path.join(LD, fn)); sheets[('body', g, sk)] = arr
        hair = {n: recolor_map(dy['hair'], *(lambda c: colorsys.rgb_to_hls(*[x / 255 for x in c])[0::2])(hc)) for n, hc in HAIRS.items()}
        # rgb_to_hls returns (h,l,s); [0::2] = (h,s)
        kit['bodies'][g][sk] = {"file": 'layers/' + fn, "hair": hair}
# layers
for lid, (slot, name, fn) in LAYERS.items():
    arr, dy = render_layer_sheet(lambda c, p, B, f, fn=fn: fn(c, p, B))
    f = f'{lid}.png'; Image.fromarray(arr).save(os.path.join(LD, f)); sheets[lid] = arr
    kit['layers'][lid] = {"slot": slot, "name": name, "z": SLOTS.index(slot), "file": 'layers/' + f,
                          "dyes": {k: [hexc(c) for c in v] for k, v in dy.items()}, "palettes": presets_for(dy)}
json.dump(kit, open(os.path.join(OUT, 'sprite-kit.json'), 'w'))

def over(dst, src):
    m = src[..., 3] > 0; dst[m] = src[m]; return dst
def compose(g, sk, ids):
    a = sheets[('body', g, sk)].copy()
    for lid in sorted(ids, key=lambda i: SLOTS.index(LAYERS[i][0])): over(a, sheets[lid])
    return a
UW = {'male': 'uw_briefs', 'female': 'uw_sports'}
for g in ('male', 'female'):
    for sk in SKINS:
        a = compose(g, sk, [UW[g]])
        n = f'base_{g}_{sk}.png'; Image.fromarray(a).save(os.path.join(OUT, n))
        if sk == 'medium':
            Image.fromarray(a).save(os.path.join(OUT, f'base_{g}.png')); preview(Image.fromarray(a), os.path.join(PV, f'base_{g}_x4.png'))
        add_entry(M, {"name": f"base_{g}_{sk}", "category": "playable-base", "file": n, "frame": [FW, FH], "frames": 20,
                      "rows": kit['rowsLayout'], "note": "body+underwear baked (never nude)"})
comp = {}
for cl, ids in CLASSES.items():
    for g in ('male', 'female'):
        a = compose(g, 'medium' if g == 'male' else 'light', [UW[g]] + ids); comp[(cl, g)] = a
        n = f'class_{cl}_{g}.png'; Image.fromarray(a).save(os.path.join(OUT, n))
        add_entry(M, {"name": f"class_{cl}_{g}", "category": "playable-class-composite", "file": n, "frame": [FW, FH], "frames": 20,
                      "rows": kit['rowsLayout'], "layers": [UW[g]] + ids})
for lid, (slot, name, fn) in LAYERS.items():
    add_entry(M, {"name": lid, "category": "layer", "slot": slot, "z": SLOTS.index(slot), "file": f'layers/{lid}.png',
                  "frame": [FW, FH], "frames": 20, "rows": kit['rowsLayout']})
M['layerOrder'] = {s: i for i, s in enumerate(SLOTS)}
M['sheetLayout'] = {"cols": 4, "rows": kit['rowsLayout'], "note": "walk rows use cols 0-2; idle/action rows: col = down,up,left,right"}
save_manifest(M)
# PLAYABLE-CLASSES: columns = classes, rows = male / female sheets
BG = (52, 50, 66, 255)
cw, ch = FW * 4 + 8, FH * 6 + 8
big = Image.new('RGBA', (cw * len(CLASSES), ch * 2), BG)
for i, cl in enumerate(CLASSES):
    for j, g in enumerate(('male', 'female')):
        big.alpha_composite(Image.fromarray(comp[(cl, g)]), (i * cw + 4, j * ch + 4))
big.save(os.path.join(OUT, 'PLAYABLE-CLASSES.png')); preview(big, os.path.join(OUT, 'PLAYABLE-CLASSES_x4.png'))
# quick look: idle-down row of each
ql = Image.new('RGBA', (FW * 16, FH * 2), BG)
for i, cl in enumerate(CLASSES):
    for j, g in enumerate(('male', 'female')):
        ql.alpha_composite(Image.fromarray(comp[(cl, g)][4 * FH:5 * FH, :]).crop((0, 0, FW * 4, FH)) if False else Image.fromarray(comp[(cl, g)][4 * FH:5 * FH, 0:FW]), ((i * 2 + j) * FW, 0))
        ql.alpha_composite(Image.fromarray(comp[(cl, g)][5 * FH:6 * FH, 0:FW]), ((i * 2 + j) * FW, FH))
for k, g in enumerate(('male', 'female')):
    ql.alpha_composite(Image.fromarray(sheets[('body', g, 'medium')][4 * FH:5 * FH, 0:FW]), ((14 + k) * FW, 0))
preview(ql, os.path.join(PV, 'quicklook_x4.png'))
print('ok')
