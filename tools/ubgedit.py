# -*- coding: utf-8 -*-
import os, sys, struct, collections
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE); ROOT = os.path.dirname(WORK)
CH = os.path.join(WORK, 'util', 'char')
sys.path.insert(0, HERE)
import ubg

class Store:
    def __init__(self):
        self.ncg = {}; self.nsc = {}
    def tiles(self, g):
        if g not in self.ncg:
            b = open(os.path.join(CH, g + '.ncg'), 'rb').read()
            self.ncg[g] = [b[i:i + 32] for i in range(0, len(b) // 32 * 32, 32)]
        return self.ncg[g]
    def map(self, n):
        if n not in self.nsc:
            b = open(os.path.join(CH, n + '.nsc'), 'rb').read()
            self.nsc[n] = list(struct.unpack_from('<%dH' % (len(b) // 2), b))
        return self.nsc[n]
    def users(self, g):
        res = []
        for f in os.listdir(CH):
            if not f.endswith('.nsc'): continue
            n = f[:-4]
            if n[0] in 'xy' or (n[0] == 'j' and ubg.pair(n) == g): res.append(n)
        return res
    def save(self, outdir):
        for g, t in self.ncg.items(): open(os.path.join(outdir, g + '.ncg'), 'wb').write(b''.join(t))
        for n, m in self.nsc.items(): open(os.path.join(outdir, n + '.nsc'), 'wb').write(struct.pack('<%dH' % len(m), *m))

def tpx(tb):
    a = np.frombuffer(tb, np.uint8); return np.stack([a & 15, a >> 4], -1).reshape(8, 8).astype(np.int32)
def pxt(p):
    p = p.astype(np.uint8); return bytes((p[:, 0::2] | (p[:, 1::2] << 4)).ravel())

def render(S, n, g):
    t = S.tiles(g); m = S.map(n); H = len(m) // 32
    img = np.zeros((H * 8, 256), np.int32)
    for i, e in enumerate(m):
        ti = e & 0x3ff
        a = tpx(t[ti]) if ti < len(t) else np.zeros((8, 8), np.int32)
        if e & 0x400: a = a[:, ::-1]
        if e & 0x800: a = a[::-1]
        img[(i // 32) * 8:(i // 32) * 8 + 8, (i % 32) * 8:(i % 32) * 8 + 8] = a
    return img

def mask_text(W, H, text, size=12, align='c', x=None, font='NanumSquareNeo-dEb.ttf', dy=0):
    S = 4
    while True:
        f = ImageFont.truetype(os.path.join(ROOT, font), size * S)
        im = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(im)
        lines = text.split('\n')
        tw = max(d.textlength(l, font=f) for l in lines)
        if tw <= (W - 2) * S or size <= 8: break
        size -= 1
    lh = size * S * 1.15
    tot = lh * len(lines)
    bb = d.textbbox((0, 0), '가', font=f)
    y0 = (H * S - tot) / 2 + dy * S
    for i, l in enumerate(lines):
        lw = d.textlength(l, font=f)
        xx = (W * S - lw) / 2 if align == 'c' else (x or 1) * S
        d.text((xx, y0 + i * lh + (lh - (bb[3] - bb[1])) / 2 - bb[1]), l, font=f, fill=255)
    return np.asarray(im.resize((W, H), Image.BOX), np.float32) / 255

def edit(S, n, rect, text, size=12, align='c', g=None, ink=None, x=None, gradient=False, dy=0):
    g = g or ubg.pair(n)
    img = render(S, n, g)
    x0, y0, x1, y1 = rect
    reg = img[y0:y1, x0:x1].copy()
    if gradient:
        bgrow = np.array([collections.Counter(r[:3].tolist() + r[-3:].tolist()).most_common(1)[0][0] for r in reg])
        bgmap = np.repeat(bgrow[:, None], reg.shape[1], 1)
    else:
        bgc = collections.Counter(reg.ravel().tolist()).most_common(1)[0][0]
        bgmap = np.full(reg.shape, bgc)
    mask = reg != bgmap
    if ink is None:
        vals = reg[mask]
        bgv = bgmap[0, 0]
        ink = int(max(set(vals.tolist()), key=lambda v: (abs(v - bgv), (vals == v).sum()))) if len(vals) else 15
    new = np.where(mask, bgmap, reg)
    m = mask_text(x1 - x0, y1 - y0, text, size, align, x, dy=dy)
    val = np.rint(bgmap + (ink - bgmap) * m).astype(np.int32)
    new = np.where(m > 0.08, val, new)
    img[y0:y1, x0:x1] = new
    commit(S, n, g, img, rect)

def get_use(S, g):
    if not hasattr(S, 'use'): S.use = {}
    if g not in S.use:
        use = collections.Counter()
        for u in S.users(g):
            for e in S.map(u): use[e & 0x3ff] += 1
        S.use[g] = use
    return S.use[g]

def commit(S, n, g, img, rect):
    t = S.tiles(g); m = S.map(n); use = get_use(S, g)
    x0, y0, x1, y1 = rect
    for ty in range(y0 // 8, (y1 + 7) // 8):
        for tx in range(x0 // 8, (x1 + 7) // 8):
            k = ty * 32 + tx
            if k >= len(m): continue
            e = m[k]; ti = e & 0x3ff
            px = img[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8].copy()
            if e & 0x400: px = px[:, ::-1]
            if e & 0x800: px = px[::-1]
            nb = pxt(px)
            if ti < len(t) and nb == t[ti]: continue
            use[ti] -= 1
            # existing identical tile?
            try:
                j = t.index(nb)
            except ValueError:
                j = None
            if j is None:
                if use[ti] == 0:
                    j = ti; t[ti] = nb
                else:
                    free = [q for q in range(len(t)) if use[q] <= 0 and q != 0]
                    if free: j = free[0]; t[j] = nb
                    else:
                        if len(t) >= 1024: raise RuntimeError('tile overflow ' + g)
                        t.append(nb); j = len(t) - 1
            use[j] += 1
            m[k] = (e & 0xF000) | (e & 0x0C00) | j
