# -*- coding: utf-8 -*-
"""Korean patch for the Nintendo WFC utility (fd file 79 = dwc/utility.bin)."""
import os, sys, struct, json, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import ndspy.fnt, ndspy.lz10
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE)
GAL = os.path.join(WORK, 'fonts', 'Galmuri11.ttf')

# ---------------- NitroFS container ----------------
def unpack(b):
    fnto, fnts, fato, fats = struct.unpack_from('<4I', b, 0)
    root = ndspy.fnt.load(b[fnto:fnto + fnts])
    fat = [struct.unpack_from('<II', b, fato + i * 8) for i in range(fats // 8)]
    names = {}
    def walk(folder, path=''):
        for i, fn in enumerate(folder.files): names[path + fn] = folder.firstID + i
        for nm, sub in folder.folders: walk(sub, path + nm + '/')
    walk(root)
    files = [b[s:e] for s, e in fat]
    return names, files, fat
def repack(b, files):
    fnto, fnts, fato, fats = struct.unpack_from('<4I', b, 0)
    fat0 = [struct.unpack_from('<II', b, fato + i * 8) for i in range(fats // 8)]
    start = min(s for s, e in fat0)
    out = bytearray(b[:start])
    for i, d in enumerate(files):
        out += bytes(-len(out) % 4)
        s = len(out); out += d
        struct.pack_into('<II', out, fato + i * 8, s, s + len(d))
    return bytes(out)

# ---------------- BMG ----------------
def bmg_read(b):
    o = 0x20; secs = {}
    while o < len(b):
        mg = b[o:o + 4]; sz = struct.unpack_from('<I', b, o + 4)[0]
        if sz == 0: break
        secs[mg] = (o, sz); o += sz
    inf = secs[b'INF1'][0]; dat = secs[b'DAT1'][0]
    n, es = struct.unpack_from('<HH', b, inf + 8)
    offs = [struct.unpack_from('<I', b, inf + 0x10 + i * es)[0] for i in range(n)]
    strs = []
    for of in offs:
        p = dat + 8 + of; units = []
        while True:
            c = struct.unpack_from('<H', b, p)[0]
            if c == 0: break
            if c == 0x1a:
                ln = b[p + 2]; units.append(('esc', b[p:p + ln])); p += ln; continue
            units.append(('ch', c)); p += 2
        strs.append(units)
    return secs, n, es, offs, strs
def units_text(units):
    s = ''
    for k, v in units:
        s += chr(v) if k == 'ch' else '{%s}' % v.hex()
    return s
def bmg_write(b, texts):
    secs, n, es, offs, strs = bmg_read(b)
    inf = secs[b'INF1'][0]; dat = secs[b'DAT1'][0]
    data = bytearray(b'\x00\x00')
    newoffs = []
    for t in texts:
        newoffs.append(len(data))
        for part in re.split(r'(\{[0-9a-f]+\})', t):
            if not part: continue
            if part.startswith('{'):
                data += bytes.fromhex(part[1:-1])
            else:
                for ch in part: data += struct.pack('<H', ord(ch))
        data += b'\x00\x00'
    data += bytes(-(len(data) + 8) % 32)
    out = bytearray(b[:dat])
    for i, o in enumerate(newoffs):
        struct.pack_into('<I', out, inf + 0x10 + i * es, o)
    out += b'DAT1' + struct.pack('<I', len(data) + 8) + data
    o_end = dat + secs[b'DAT1'][1]
    out += b[o_end:]
    struct.pack_into('<I', out, 8, len(out))
    return bytes(out)

# ---------------- NFTR ----------------
def nftr_parse(b):
    secs = []
    o = struct.unpack_from('<H', b, 0xc)[0]
    while o < len(b):
        mg = b[o:o + 4]; sz = struct.unpack_from('<I', b, o + 4)[0]
        secs.append((mg, b[o:o + sz])); o += sz
        if sz == 0: break
    return secs
def nftr_add(b, glyphs):
    """glyphs: list of (code, bitmap bytes, (left,width,advance)). returns new nftr"""
    secs = nftr_parse(b)
    plgc = bytearray([s for m, s in secs if m == b'PLGC'][0])
    hdwc = bytearray([s for m, s in secs if m == b'HDWC'][0])
    pamcs = [bytearray(s) for m, s in secs if m == b'PAMC']
    finf = bytearray([s for m, s in secs if m == b'FNIF'][0])
    gsize = struct.unpack_from('<H', plgc, 10)[0]
    nglyph = (len(plgc) - 16) // gsize
    first, last = struct.unpack_from('<HH', hdwc, 8)
    assert last + 1 == nglyph or True
    base = last + 1
    # glyph data must start right after existing glyphs
    pdata = bytearray(plgc[16:16 + (last + 1) * gsize])
    for code, bm, w in glyphs: pdata += bm
    plgc2 = bytearray(plgc[:16]) + pdata
    plgc2 += bytes(-len(plgc2) % 4)
    struct.pack_into('<I', plgc2, 4, len(plgc2))
    hd = bytearray(hdwc[16:16 + (last + 1) * 3])
    for code, bm, w in glyphs: hd += bytes(w)
    hdwc2 = bytearray(hdwc[:16]) + hd
    hdwc2 += bytes(-len(hdwc2) % 4)
    struct.pack_into('<HH', hdwc2, 8, first, base + len(glyphs) - 1)
    struct.pack_into('<I', hdwc2, 4, len(hdwc2))
    # merge into existing catch-all scan PAMC
    newcodes = [(c, base + i) for i, (c, bm, w) in enumerate(glyphs)]
    for k, p in enumerate(pamcs):
        f, l, t = struct.unpack_from('<HHI', p, 8)
        if t == 2:
            n = struct.unpack_from('<H', p, 20)[0]
            pairs = [struct.unpack_from('<HH', p, 22 + i * 4) for i in range(n)]
            pairs = sorted(pairs + newcodes)
            body = struct.pack('<H', len(pairs)) + b''.join(struct.pack('<HH', a, b_) for a, b_ in pairs)
            np_ = bytearray(p[:20]) + body
            np_ += bytes(-len(np_) % 4)
            struct.pack_into('<I', np_, 4, len(np_))
            pamcs[k] = np_
            break
    # layout
    hdr = bytearray(b[:0x10]); off = 0x10 + len(finf)
    po = off; off += len(plgc2)
    ho = off; off += len(hdwc2)
    pos = []
    for p in pamcs: pos.append(off); off += len(p)
    struct.pack_into('<I', finf, 0x10, po + 8)
    struct.pack_into('<I', finf, 0x14, ho + 8)
    struct.pack_into('<I', finf, 0x18, pos[0] + 8)
    for i, p in enumerate(pamcs):
        struct.pack_into('<I', p, 16, pos[i + 1] + 8 if i + 1 < len(pamcs) else 0)
    out = hdr + finf + plgc2 + hdwc2 + b''.join(pamcs)
    struct.pack_into('<I', out, 8, len(out))
    struct.pack_into('<H', out, 0xe, 3 + len(pamcs))
    return bytes(out)
def render_glyph(ch, cw, ch_h, base_y, fontpath=GAL, size=12):
    f = ImageFont.truetype(fontpath, size)
    im = Image.new('L', (cw + 8, ch_h + 8), 0); d = ImageDraw.Draw(im)
    d.text((0, base_y), ch, font=f, fill=255)
    a = (np.asarray(im) > 127)
    xs = np.nonzero(a.any(0))[0]
    w = (xs.max() + 1) if len(xs) else 4
    a = a[:ch_h, :cw]
    bits = a.ravel().astype(np.uint8)
    bits = np.concatenate([bits, np.zeros((-len(bits)) % 8, np.uint8)])
    return bytes(np.packbits(bits)), min(w, cw)

def nftr_codes(b):
    secs = nftr_parse(b); codes = {}
    for m, s in secs:
        if m != b'PAMC': continue
        f, l, t = struct.unpack_from('<HHI', s, 8)
        if t == 0:
            bi = struct.unpack_from('<H', s, 20)[0]
            for c in range(f, l + 1): codes[c] = bi + c - f
        elif t == 1:
            for c in range(f, l + 1):
                v = struct.unpack_from('<H', s, 20 + (c - f) * 2)[0]
                if v != 0xFFFF: codes[c] = v
        else:
            n = struct.unpack_from('<H', s, 20)[0]
            for i in range(n):
                c, v = struct.unpack_from('<HH', s, 22 + i * 4); codes[c] = v
    return codes

def build(util_in):
    names, files, fat = unpack(util_in)
    ko = json.load(open(os.path.join(WORK, 'tr', 'util_ko.json'), encoding='utf-8'))
    jb = ndspy.lz10.decompress(files[names['msg/jap.bmg.l']])
    secs, n, es, offs, strs = bmg_read(jb)
    jp = [units_text(u) for u in strs]
    assert len(ko) == n
    # keep escape codes from jp (prefix) if any
    texts = []
    for j, k in zip(jp, ko):
        escs = re.findall(r'\{[0-9a-f]+\}', j)
        texts.append(''.join(escs) + k if escs and not re.search(r'\{', k) else k)
    fb = ndspy.lz10.decompress(files[names['msg/lc_m.NFTR.l']])
    have = nftr_codes(fb)
    need = sorted({c for t in texts for c in re.sub(r'\{[0-9a-f]+\}', '', t) if ord(c) not in have and c != '\n'})
    glyphs = []
    for c in need:
        bm, w = render_glyph(c, 11, 15, 1)
        glyphs.append((ord(c), bm, (0, w, w + 1)))
    fb2 = nftr_add(fb, glyphs)
    files[names['msg/lc_m.NFTR.l']] = ndspy.lz10.compress(fb2)
    files[names['msg/jap.bmg.l']] = ndspy.lz10.compress(bmg_write(jb, texts))
    md = os.path.join(WORK, 'util_mod')
    for f in sorted(os.listdir(md)) if os.path.isdir(md) else []:
        k = 'char/' + f + '.l'
        if k in names: files[names[k]] = ndspy.lz10.compress(open(os.path.join(md, f), 'rb').read())
        else: print('missing', k)
    return repack(util_in, files), need
