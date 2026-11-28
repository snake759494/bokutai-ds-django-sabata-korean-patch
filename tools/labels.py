# -*- coding: utf-8 -*-
"""Rebuild Japanese sprite labels in UI layout files with Korean text.
New tile parts are stored in new chunks appended to archive fd/0002."""
import os, sys, struct, json, collections
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from layout import parse, part_data, SH, archive
from arc2d import entries
from scipy.ndimage import binary_dilation

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORK = os.path.join(ROOT, 'work')
F16 = os.path.join(ROOT, 'NanumSquareNeo-dEb.ttf')
GAL = os.path.join(WORK, 'fonts')
SHAPE = {v: k for k, v in SH.items()}

LAYOUTS = {}
def layout(f):
    if f not in LAYOUTS:
        LAYOUTS[f] = bytearray(open(os.path.join(WORK, 'fd', f + '.bin'), 'rb').read())
    return LAYOUTS[f]

NEWPARTS = []          # list of bytes (tile data)
SLOTS_USED = {}
PARTIDX = {}
def new_part(data):
    if data not in PARTIDX:
        PARTIDX[data] = len(NEWPARTS); NEWPARTS.append(data)
    return PARTIDX[data]

def cell_wh(c):
    code = (c['attr'] >> 4) & 15
    return SH.get((code & 3, code >> 2), (8, 8))

def cell_pixels(b, ro, c):
    w, h = cell_wh(c)
    data = b''
    for k in range(c['n']):
        ref = struct.unpack_from('<I', b, ro + c['ref'] + 4 * k)[0]
        try:
            d, _ = part_data(ref)
        except Exception:
            d = b''
        data += d
    img = np.zeros((h, w), np.int32)
    tw = w // 8
    for t in range(min(len(data) // 32, tw * (h // 8))):
        a = np.frombuffer(data[t * 32:t * 32 + 32], np.uint8)
        px = np.stack([a & 15, a >> 4], 1).reshape(8, 8)
        img[(t // tw) * 8:(t // tw) * 8 + 8, (t % tw) * 8:(t % tw) * 8 + 8] = px
    hf = c['attr'] & 1; vf = c['attr'] & 2
    if hf: img = img[:, ::-1]
    if vf: img = img[::-1]
    return img

def compose(b, ro, cells):
    xs = [c['x'] for c in cells] + [c['x'] + cell_wh(c)[0] for c in cells]
    ys = [c['y'] for c in cells] + [c['y'] + cell_wh(c)[1] for c in cells]
    X0, Y0, X1, Y1 = min(xs), min(ys), max(xs), max(ys)
    img = np.zeros((Y1 - Y0, X1 - X0), np.int32)
    for c in reversed(cells):
        p = cell_pixels(b, ro, c); w, h = cell_wh(c)
        reg = img[c['y'] - Y0:c['y'] - Y0 + h, c['x'] - X0:c['x'] - X0 + w]
        reg[p > 0] = p[p > 0]
    return img, (X0, Y0, X1, Y1)

def tiles_of(img):
    h, w = img.shape
    out = bytearray()
    for ty in range(0, h, 8):
        for tx in range(0, w, 8):
            px = img[ty:ty + 8, tx:tx + 8].astype(np.uint8)
            out += (px[:, 0::2] | (px[:, 1::2] << 4)).tobytes()
    return bytes(out)

def draw_text(W, H, text, kind, size):
    if kind == 'p':
        f = ImageFont.truetype(os.path.join(GAL, size[0]), size[1])
        im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
        tw = d.textlength(text, font=f); bb = d.textbbox((0, 0), text, font=f)
        return im, f, tw, bb
    S = 4
    f = ImageFont.truetype(F16, size * S)
    im = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(im)
    tw = d.textlength(text, font=f) / S; bb = [v / S for v in d.textbbox((0, 0), text, font=f)]
    return im, f, tw, bb

def render_label(W, H, text, style):
    """returns float coverage map HxW of text."""
    kind = style.get('kind', 'f')
    if kind == 'p':
        fname, fsize = style.get('pfont', ('Galmuri9.ttf', 10))
        f = ImageFont.truetype(os.path.join(GAL, fname), fsize)
        im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
        if chr(10) in text:
            lines = text.split(chr(10)); lh = style.get('lh', 8)
            for i, ln in enumerate(lines):
                tw = d.textlength(ln, font=f); bb = d.textbbox((0, 0), ln, font=f)
                x = style.get('x', (W - tw) / 2)
                d.text((round(x), i * lh - bb[1] + style.get('dy', 0)), ln, font=f, fill=255)
            return (np.asarray(im) > 127).astype(np.float32), W
        tw = d.textlength(text, font=f); bb = d.textbbox((0, 0), text, font=f)
        x = style.get('x', (W - tw) / 2); y = (H - (bb[3] - bb[1])) / 2 - bb[1] + style.get('dy', 0)
        d.text((round(x), round(y)), text, font=f, fill=255)
        return (np.asarray(im) > 127).astype(np.float32), tw
    S = 4
    size = style.get('size', 12)
    while True:
        f = ImageFont.truetype(F16, size * S)
        im = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(im)
        tw = d.textlength(text, font=f); bb = d.textbbox((0, 0), text, font=f)
        if tw / S <= W - 2 or size <= 8: break
        size -= 1
    x = style.get('x', (W * S - tw) / 2 / S) * S
    y = (H * S - (bb[3] - bb[1])) / 2 - bb[1] + style.get('dy', 0) * S
    d.text((x, y), text, font=f, fill=255)
    m = np.asarray(im.resize((W, H), Image.BOX), np.float32) / 255
    return m, tw / S

def analyze(img):
    cnt = collections.Counter(img[img > 0].ravel().tolist())
    return [c for c, _ in cnt.most_common()]

def apply(spec):
    f = spec['file']; b = layout(f)
    el, ro = parse(bytes(b))
    e = el[spec['elem']]
    sel = spec.get('cells')
    cells = [c for k, c in enumerate(e['cells']) if (sel is None or k in sel)]
    if spec.get('rect'):
        rx0, ry0, rx1, ry1 = spec['rect']
        cells = [c for c in cells if c['x'] >= rx0 and c['y'] >= ry0 and c['x'] + cell_wh(c)[0] <= rx1 and c['y'] + cell_wh(c)[1] <= ry1]
    cells = [c for c in cells if struct.unpack_from('<I', b, ro + c['ref'])[0] >> 16 != 0xFFFF]
    if not cells: return None
    img, (X0, Y0, X1, Y1) = compose(bytes(b), ro, cells)
    order = analyze(img)
    style = spec.get('style', {})
    band = style.get('band', None)          # index used as background band, or None (transparent)
    if band == 'auto':
        band = order[0]
    text_idx = style.get('idx')
    if text_idx is None:
        rest = [c for c in order if c != band]
        text_idx = rest[:3] if rest else [1]
    # target area
    H = Y1 - Y0
    W = spec.get('width', X1 - X0)
    cx = (X0 + X1) / 2 + spec.get('shift', 0)
    m, tw = render_label(W, H, spec['text'], style)
    new = np.zeros((H, W), np.int32)
    if style.get('overlay'):
        W = X1 - X0
        m, tw = render_label(W, H, spec['text'], style)
        new = img.copy()
        if style.get('auto') == 'transparent':
            style = dict(style); style['fill'] = 0; style['erase'] = order; style['ink'] = order[0]
        elif style.get('auto'):
            style = dict(style); style['fill'] = order[0]; style['erase'] = order[1:]; style['ink'] = order[1] if len(order) > 1 else 1
        txt = style['erase']
        fill = style['fill']
        reg = style.get('region')   # (x0,y0,x1,y1) relative, area for text
        if reg:
            reg = (reg[0], reg[1], min(reg[2], W), min(reg[3], H))
        if isinstance(fill, int):
            if reg:
                x0, y0, x1, y1 = reg; sub = new[y0:y1, x0:x1]
                sub[np.isin(sub, txt)] = fill
            else:
                new[np.isin(new, txt)] = fill
        if reg:
            x0, y0, x1, y1 = reg
            m2, tw = render_label(x1 - x0, y1 - y0, spec['text'], style)
            m = np.zeros((H, W), np.float32); m[y0:y1, x0:x1] = m2
        if style.get('kind', 'f') == 'f' and style.get('aa', True):
            ia = style.get('idx', [style['ink']] * 3)
            new[m > 0.15] = ia[2]; new[m > 0.4] = ia[1]; new[m > 0.66] = ia[0]
        else:
            body = m > 0.5
            new[body] = style['ink']
        band = None
    elif band is not None:
        bw = int(min(W, max(tw + style.get('pad', 8), style.get('minband', 0))))
        bx = (W - bw) // 2
        new[style.get('bandy0', 0):H - style.get('bandy1', 0), bx:bx + bw] = band
    if style.get('overlay'):
        pass
    elif style.get('kind') == 'p':
        body = m > 0.5
        if style.get('outline') is not None:
            ring = binary_dilation(body, iterations=1) & ~body
            new[ring] = style['outline']
        new[body] = text_idx[0]
    else:
        lv = style.get('levels', [0.15, 0.4, 0.66])
        idxs = text_idx + [text_idx[-1]] * 3
        # darkest/main level = idxs[0]
        if style.get('outline') is not None:
            body = m > 0.45
            ring = binary_dilation(body, iterations=1) & ~body
            new[ring] = style['outline']
        new[m > lv[0]] = idxs[2]
        new[m > lv[1]] = idxs[1]
        new[m > lv[2]] = idxs[0]
    # cut into cells: build new cell layout (32x16 or 64x32 etc.) covering W x H
    nx0 = int(round(cx - W / 2))
    if style.get('inplace'):
        nx0 = X0
        pieces = [(c['x'] - X0, c['y'] - Y0) + tuple(cell_wh(c)) for c in cells]
    else:
        pieces = plan_cells(W, H, len(cells))
    # slot ownership
    owners = collections.defaultdict(set)
    for ee in el:
        for kk, cc in enumerate(ee['cells']):
            for q in range(max(cc['n'], 1)):
                owners[cc['ref'] + 4 * q].add((ee['i'], kk))
    mine = {(e['i'], e['cells'].index(c)) for c in cells}
    shared_ok = spec.get('shared_ok')
    free = sorted(sl for sl, ow in owners.items() if ow <= mine)
    used_slots = SLOTS_USED.setdefault(f, set())
    free = [sl for sl in free if sl not in used_slots]
    for k, c in enumerate(cells):
        if k < len(pieces):
            px, py, pw, ph = pieces[k]
            sub = np.zeros((ph, pw), np.int32)
            hh = min(ph, H - py); ww = min(pw, W - px)
            sub[:hh, :ww] = new[py:py + hh, px:px + ww]
            data = tiles_of(sub)
            x, y = nx0 + px, Y0 + py
        else:
            pw, ph = 8, 8; data = bytes(32); x, y = c['x'], c['y']
        pi = new_part(data)
        sh, sz = SHAPE[(pw, ph)]
        attr = (c['attr'] & ~0xF3) | (((sz << 2) | sh) << 4)
        if shared_ok:
            slot = c['ref']
        else:
            if free:
                slot = free.pop(0)
            else:
                slot = len(b) - ro; b.extend(bytes(4))
        used_slots.add(slot)
        struct.pack_into('<HhhHI', b, c['pos'], attr, x, y, 1, slot)
        struct.pack_into('<I', b, ro + slot, 0xFFFF0000 | pi)
    return new

def plan_cells(W, H, n):
    """cover W x H (H<=16 or 32) with up to n OBJ rectangles. returns list of (x,y,w,h)."""
    if H <= 8: opts = [(32, 8), (16, 8), (8, 8)]
    elif H <= 16: opts = [(32, 16), (16, 16), (8, 16)]
    else: opts = [(64, 32), (32, 32), (16, 32)]
    hh = opts[0][1]
    res = []; x = 0
    rows = [(y, min(hh, H - y)) for y in range(0, H, hh)]
    for y, _ in rows:
        x = 0
        while x < W:
            rem = W - x
            for w, h in opts:
                if w <= rem or (w, h) == opts[-1]:
                    break
            if len(res) >= n:
                # widen: use bigger shape at end
                break
            res.append((x, y, w, h)); x += w
    if sum(w for _, _, w, _ in res if _ == 0) < W and n:
        # not enough cells: upgrade to double-height wide shapes
        big = {(32, 16): (64, 32), (32, 8): (64, 32), (16, 16): (32, 32)}
        res = []; x = 0
        while x < W and len(res) < n:
            w, h = (64, 32) if W - x > 32 else (32, 16 if H <= 16 else 32)
            res.append((x, 0, w, h)); x += w
    return res

def link():
    """place NEWPARTS into donor chunks (same size); returns {chunk_index: bytes}"""
    import pickle
    donors, _ = pickle.load(open(os.path.join(WORK, 'donors.pkl'), 'rb'))
    b2 = open(os.path.join(WORK, 'fd', '0002.bin'), 'rb').read()
    E = entries(b2)
    out = {}; refmap = {}
    di = 0; cur = []; cap = 0
    def flush():
        nonlocal cur
        if not cur: return
        ci = donors[di]
        n = len(cur); nt = sum(len(d) // 32 for d in cur)
        to = 0x10 + n * 4
        tab = b''; tiles = b''
        for d in cur:
            tab += struct.pack('<HH', len(d) // 32, len(tiles)); tiles += d
        data = struct.pack('<4I', n, nt, 0x10, to) + tab + tiles
        size = E[ci][1]
        assert len(data) <= size
        out[ci] = data + bytes(size - len(data))
        cur = []
    used = 0x10
    for i, d in enumerate(NEWPARTS):
        size = E[donors[di]][1]
        if used + 4 + len(d) > size:
            flush(); di += 1; used = 0x10
        refmap[i] = (donors[di], len(cur)); cur.append(d); used += 4 + len(d)
    flush()
    for f, b in LAYOUTS.items():
        el, ro = parse(bytes(b))
        for p in range(ro, len(b) - 3, 4):
            v = struct.unpack_from('<I', b, p)[0]
            if v >> 16 == 0xFFFF:
                ci, pi = refmap[v & 0xFFFF]
                struct.pack_into('<I', b, p, 0x40000000 | ((ci - 1) << 16) | pi)
    return out
