# -*- coding: utf-8 -*-
"""Edit text drawn in metatile BG files (fd 1099 / 1108 type)."""
import os, sys, struct, collections
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE); ROOT = os.path.dirname(WORK)

class BG:
    def __init__(self, path):
        b = open(path, 'rb').read(); self.raw = b
        self.H = list(struct.unpack_from('<12I', b, 0))
        H = self.H
        nt, nm, st, mp, sc = H[3], H[4], H[7], H[8], H[9]
        self.tiles = [b[st + i * 32:st + i * 32 + 32] for i in range(nt)]
        self.tidx = {}
        for i, t in enumerate(self.tiles): self.tidx.setdefault(t, i)
        self.metas = [list(struct.unpack_from('<4H', b, mp + i * 8)) for i in range(nm)]
        self.midx = {}
        for i, m in enumerate(self.metas): self.midx.setdefault(tuple(m), i)
        self.scr = []
        for s in range(H[2]):
            w, h, _, off, chk = struct.unpack_from('<5I', b, 0x2c + s * 20)
            self.scr.append([w, h, off, list(struct.unpack_from('<%dH' % (w * h), b, sc + off))])
        self.tail = b[sc + max(o + w * h * 2 for w, h, o, _ in self.scr):]
    def tile_px(self, t):
        a = np.frombuffer(self.tiles[t], np.uint8); return np.stack([a & 15, a >> 4], -1).reshape(8, 8).astype(np.int32)
    def meta_px(self, m):
        out = np.zeros((16, 16), np.int32)
        for k, (ox, oy) in enumerate(((0, 0), (8, 0), (0, 8), (8, 8))):
            e = self.metas[m][k]; px = self.tile_px(e & 0x3ff)
            if e & 0x400: px = px[:, ::-1]
            if e & 0x800: px = px[::-1]
            out[oy:oy + 8, ox:ox + 8] = px
        return out
    def render(self, s):
        w, h, off, mp = self.scr[s]
        img = np.zeros((h * 16, w * 16), np.int32)
        for my in range(h):
            for mx in range(w):
                img[my * 16:my * 16 + 16, mx * 16:mx * 16 + 16] = self.meta_px(mp[my * w + mx])
        return img
    def commit(self, s, img, cells):
        w, h, off, mp = self.scr[s]
        for (mx, my) in cells:
            old = self.metas[mp[my * w + mx]]
            ent = []
            for k, (ox, oy) in enumerate(((0, 0), (8, 0), (0, 8), (8, 8))):
                px = img[my * 16 + oy:my * 16 + oy + 8, mx * 16 + ox:mx * 16 + ox + 8].astype(np.uint8)
                tb = bytes((px[:, 0::2] | (px[:, 1::2] << 4)).ravel())
                if tb not in self.tidx:
                    self.tidx[tb] = len(self.tiles); self.tiles.append(tb)
                ent.append((old[k] & 0xF000) | self.tidx[tb])
            key = tuple(ent)
            if key not in self.midx:
                self.midx[key] = len(self.metas); self.metas.append(ent)
            mp[my * w + mx] = self.midx[key]
    def save(self, path):
        H = self.H[:]
        H[3] = len(self.tiles); H[4] = len(self.metas)
        st = H[7]; H[8] = st + len(self.tiles) * 32; H[9] = H[8] + len(self.metas) * 8
        out = bytearray(self.raw[:st])
        struct.pack_into('<12I', out, 0, *H)
        out += b''.join(self.tiles)
        out += b''.join(struct.pack('<4H', *m) for m in self.metas)
        scr = bytearray()
        for w, h, off, mp in self.scr:
            need = off + w * h * 2
            if len(scr) < need: scr += bytes(need - len(scr))
            struct.pack_into('<%dH' % (w * h), scr, off, *mp)
        out += scr + self.tail
        assert len(self.tiles) <= 1024, len(self.tiles)
        open(path, 'wb').write(bytes(out))

def font_mask(W, H, text, kind='f', size=12, x=None, dy=0):
    if kind == 'p':
        f = ImageFont.truetype(os.path.join(WORK, 'fonts', size[0]), size[1])
        im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
        tw = d.textlength(text, font=f); bb = d.textbbox((0, 0), text, font=f)
        xx = (W - tw) / 2 if x is None else x
        d.text((round(xx), round((H - (bb[3] - bb[1])) / 2 - bb[1] + dy)), text, font=f, fill=255)
        return (np.asarray(im) > 127).astype(np.float32)
    S = 4
    while True:
        f = ImageFont.truetype(os.path.join(ROOT, 'NanumSquareNeo-dEb.ttf'), size * S)
        im = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(im)
        tw = d.textlength(text, font=f); bb = d.textbbox((0, 0), text, font=f)
        if tw <= W * S or size <= 8: break
        size -= 1
    xx = (W * S - tw) / 2 if x is None else x * S
    d.text((xx, (H * S - (bb[3] - bb[1])) / 2 - bb[1] + dy * S), text, font=f, fill=255)
    return np.asarray(im.resize((W, H), Image.BOX), np.float32) / 255

def edit(bg, s, rect, text, kind='f', size=12, align='l', pad=0, dy=0):
    """rect: area containing the old text (screen px). old text pixels = non-background inside rect."""
    img = bg.render(s)
    x0, y0, x1, y1 = rect
    reg = img[y0:y1, x0:x1]
    cnt = collections.Counter(reg.ravel().tolist()).most_common()
    bgc = cnt[0][0]
    mask = reg != bgc
    ys, xs = np.nonzero(mask)
    tx0 = xs.min() if len(xs) else 0
    tcnt = collections.Counter(reg[mask].ravel().tolist()).most_common()
    idx = [c for c, _ in tcnt] or [1]
    # order AA: main = most common
    reg[mask] = bgc
    W, H = x1 - x0, y1 - y0
    xpos = None if align == 'c' else tx0 + pad
    m = font_mask(W, H, text, kind, size, x=xpos, dy=dy)
    if kind == 'p':
        reg[m > 0.5] = idx[0]
    else:
        lv = idx + [idx[-1]] * 3
        reg[m > 0.15] = lv[2] if len(idx) > 2 else lv[0]
        reg[m > 0.4] = lv[1] if len(idx) > 1 else lv[0]
        reg[m > 0.66] = lv[0]
    img[y0:y1, x0:x1] = reg
    cells = {(mx, my) for my in range(y0 // 16, (y1 + 15) // 16) for mx in range(x0 // 16, (x1 + 15) // 16)}
    bg.commit(s, img, cells)

def find_items(img, ink=(1,), gap=20):
    H, W = img.shape
    m = np.isin(img, ink)
    rows = m.any(1)
    items = []
    y = 0
    while y < H:
        if rows[y]:
            y0 = y
            while y < H and rows[y]: y += 1
            y1 = y
            cols = m[y0:y1].any(0)
            x = 0
            while x < W:
                if cols[x]:
                    x0 = x; last = x
                    while x < W and (x - last) <= gap:
                        if cols[x]: last = x
                        x += 1
                    items.append((x0, y0, last + 1, y1))
                else:
                    x += 1
        else:
            y += 1
    return items
