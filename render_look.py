#!/usr/bin/env python3
"""Render a Fellowship Club look code (FCL1.<b64url JSON> or FCL2.<b64url JSON>) to the exact sheet PNG + JSON the
sprite generator page exports (byte-identical). Usage:
    python3 render_look.py FCL2.xxxxx [out_prefix]
Writes <prefix>.png + <prefix>.json (player), and when the look has them, <prefix>_pet.png/.json and
<prefix>_mount.png/.json. Default prefix: look_<hash8>. Needs Pillow + numpy. Reads sprite-kit.json and layers/, pets/ next to this file."""
import sys, os, json, base64, zlib, struct, hashlib
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
SLOTS = ['body', 'underwear', 'clothes', 'armor', 'outer', 'hat', 'held', 'accessories']
CATS = ['horns', 'back', 'tail', 'mane', 'feet', 'saddle', 'face']

def load_kit():
    return json.load(open(os.path.join(HERE, 'sprite-kit.json')))

def parse_code(code):
    code = code.strip()
    if not (code.startswith('FCL1.') or code.startswith('FCL2.')): raise ValueError('not an FCL1/FCL2 code')
    s = code[5:]; s += '=' * (-len(s) % 4)
    return json.loads(base64.urlsafe_b64decode(s).decode('utf8'))

def norm_creature(c):
    if not c or not c.get('sp'): return None
    o = {"sp": c['sp']}
    for k in CATS:
        if c.get(k): o[k] = c[k]
    if c.get('pal'): o['pal'] = c['pal']
    if c.get('acc'): o['acc'] = c['acc']
    return o

def norm_look(look):
    o = {"v": 1, "body": 'B' if look.get('body') == 'B' else 'A', "skin": look.get('skin'), "hairc": look.get('hairc'),
         "wear": [[w[0], (w[1] if len(w) > 1 and w[1] else None)] for w in look.get('wear', [])]}
    dflt = 'ponytail' if o['body'] == 'B' else 'short'
    if look.get('hair') and look['hair'] != dflt: o['hair'] = look['hair']
    if look.get('pet') and look['pet'].get('sp'): o['pet'] = norm_creature(look['pet'])
    if look.get('mount') and look['mount'].get('sp'): o['mount'] = norm_creature(look['mount'])
    if 'hair' in o or 'pet' in o or 'mount' in o: o['v'] = 2
    return o

def look_code(look):
    n = norm_look(look); s = json.dumps(n, separators=(',', ':'))
    return ('FCL2.' if n['v'] == 2 else 'FCL1.') + base64.urlsafe_b64encode(s.encode('utf8')).decode().rstrip('=')

def layer_stack(kit, look):
    g = 'female' if look.get('body') == 'B' else 'male'
    sk = look.get('skin') if look.get('skin') in kit['bodies'][g] else kit['skins'][0]
    bd = kit['bodies'][g][sk]
    out = [{"slot": "body", "id": f"body_{g}_{sk}", "file": bd['file'], "maps": [bd['hair'].get(look.get('hairc')) if look.get('hairc') else None], "palette": look.get('hairc') or None}]
    wear = [w for w in look.get('wear', []) if w[0] in kit['layers']]
    wear = [w for w, i in sorted([(w, i) for i, w in enumerate(wear)], key=lambda t: (kit['layers'][t[0][0]]['z'], t[1]))]
    hs = None
    if kit.get('hairStyles'):
        hs = look.get('hair') if look.get('hair') in kit['hairStyles'] else kit['hairDefault'][g]
    state = {'done': hs is None}
    def push_hair():
        H = kit['hairStyles'][hs]
        out.append({"slot": "hair", "id": 'hair_' + hs, "file": H['file'], "maps": [H['maps'].get(look.get('hairc')) if look.get('hairc') else None], "palette": look.get('hairc') or None})
        state['done'] = True
    for w in wear:
        L = kit['layers'][w[0]]; pal = w[1] if len(w) > 1 else None; maps = []
        if not state['done'] and L['z'] > kit['hairZ']: push_hair()
        if pal:
            for ch in sorted(L['palettes']):
                if pal in L['palettes'][ch]: maps.append(L['palettes'][ch][pal])
        out.append({"slot": L['slot'], "id": w[0], "file": L['file'], "maps": maps, "palette": pal or None})
    if not state['done']: push_hair()
    return out

def creature_stack(kit, c):
    S = kit['creatures']['species'][c['sp']]
    out = [{"cat": "body", "id": c['sp'], "file": S['file'], "maps": [S['palettes'][c['pal']]] if c.get('pal') in S['palettes'] else [], "palette": c.get('pal') or None}]
    for cat in kit['creatures']['partOrder']:
        pid = c.get(cat) or S['defaults'][cat]
        P = S['parts'].get(cat, {}).get(pid)
        if not P: continue
        out.append({"cat": cat, "id": pid, "file": P['file'], "maps": [P['palettes'][c['acc']]] if c.get('acc') in P['palettes'] else [], "palette": c.get('acc') or None})
    return out

_cache = {}
def pix(file):
    if file not in _cache:
        _cache[file] = np.array(Image.open(os.path.join(HERE, file)).convert('RGBA'))
    return _cache[file]

def _hexint(h): return int(h[1:], 16)
def compose_stack(stack, W, H):
    out = np.zeros((H, W, 4), np.uint8)
    for l in stack:
        src = pix(l['file']).copy()
        mask = src[..., 3] > 0
        maps = [m for m in l['maps'] if m]
        if maps:
            key = (src[..., 0].astype(np.int64) << 16) | (src[..., 1].astype(np.int64) << 8) | src[..., 2]
            done = ~mask
            for m in maps:
                for k, v in m.items():
                    sel = (key == _hexint(k)) & ~done
                    if sel.any():
                        d = _hexint(v); src[sel, 0] = d >> 16; src[sel, 1] = (d >> 8) & 255; src[sel, 2] = d & 255; done |= sel
        out[mask] = src[mask]
    return out

def compose(kit, look):
    return compose_stack(layer_stack(kit, look), kit['frame'][0] * kit['cols'], kit['frame'][1] * kit['rows'])

def compose_creature(kit, c):
    n = kit['creatures']['species'][c['sp']]['size'] * 4
    return compose_stack(creature_stack(kit, c), n, n)

def encode_png(rgba):
    H, W = rgba.shape[:2]
    raw = b''.join(b'\x00' + rgba[y].tobytes() for y in range(H))
    z = bytearray(b'\x78\x01'); n = max(1, -(-len(raw) // 65535))
    for b in range(n):
        s = b * 65535; chunk = raw[s:s + 65535]; L = len(chunk)
        z += bytes([1 if b == n - 1 else 0, L & 255, L >> 8, (~L) & 255, ((~L) >> 8) & 255]) + chunk
    z += struct.pack('>I', zlib.adler32(raw) & 0xffffffff)
    def ch(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 6, 0, 0, 0)) + ch(b'IDAT', bytes(z)) + ch(b'IEND', b'')

def export_json(kit, look):
    dirs = ['down', 'up', 'left', 'right']; anims = {}
    for i, d in enumerate(dirs): anims['walk_' + d] = {"row": i, "col": 0, "frames": 3, "fps": kit['fps']['walk'], "loop": True, "seq": [0, 1, 2, 1]}
    for i, d in enumerate(dirs): anims['idle_' + d] = {"row": 4, "col": i, "frames": 1, "fps": kit['fps']['idle'], "loop": True, "seq": [0]}
    for i, d in enumerate(dirs): anims['action_' + d] = {"row": 5, "col": i, "frames": 1, "fps": kit['fps']['action'], "loop": False, "seq": [0]}
    return {"format": "fc-sprite/1", "look": norm_look(look), "frame": {"w": kit['frame'][0], "h": kit['frame'][1]},
            "sheet": {"w": kit['frame'][0] * kit['cols'], "h": kit['frame'][1] * kit['rows'], "cols": kit['cols'], "rows": kit['rows'], "rowsLayout": kit['rowsLayout']},
            "anims": anims, "slots": SLOTS,
            "layers": [{"slot": l['slot'], "id": l['id'], "palette": l['palette']} for l in layer_stack(kit, look)]}

def export_creature_json(kit, c):
    S = kit['creatures']['species'][c['sp']]; K = kit['creatures']; anims = {}
    for i, d in enumerate(K['rows']):
        anims['idle_' + d] = {"row": i, "col": 0, "frames": 1, "fps": K['fps']['idle'], "loop": True, "seq": [0]}
        anims['walk_' + d] = {"row": i, "col": 1, "frames": 2, "fps": K['fps']['walk'], "loop": True, "seq": [0, 1]}
        anims['action_' + d] = {"row": i, "col": 3, "frames": 1, "fps": K['fps']['action'], "loop": False, "seq": [0]}
    o = {"format": "fc-creature/1", "kind": S['kind'], "species": c['sp'], "look": norm_creature(c), "frame": {"w": S['size'], "h": S['size']},
         "sheet": {"w": S['size'] * 4, "h": S['size'] * 4, "cols": 4, "rows": 4, "colsLayout": K['cols'], "rowsLayout": K['rows']}, "anims": anims,
         "layers": [{"part": l['cat'], "id": l['id'], "palette": l['palette']} for l in creature_stack(kit, c)]}
    if S.get('rider'): o['rider'] = S['rider']
    return o

def jdump(o):  # matches JSON.stringify(o, null, 1)
    return json.dumps(o, indent=1, ensure_ascii=False)

def render(code, prefix=None):
    kit = load_kit(); look = parse_code(code)
    prefix = prefix or 'look_' + hashlib.sha1(code.encode()).hexdigest()[:8]
    files = []
    open(prefix + '.png', 'wb').write(encode_png(compose(kit, look))); open(prefix + '.json', 'w').write(jdump(export_json(kit, look)))
    files += [prefix + '.png', prefix + '.json']
    for kind in ('pet', 'mount'):
        c = look.get(kind)
        if c and c.get('sp') in kit.get('creatures', {}).get('species', {}):
            open(f'{prefix}_{kind}.png', 'wb').write(encode_png(compose_creature(kit, c)))
            open(f'{prefix}_{kind}.json', 'w').write(jdump(export_creature_json(kit, c)))
            files += [f'{prefix}_{kind}.png', f'{prefix}_{kind}.json']
    return files

if __name__ == '__main__':
    if len(sys.argv) < 2: print(__doc__); sys.exit(1)
    print(*render(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None), sep='\n')
