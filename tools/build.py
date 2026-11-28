# -*- coding: utf-8 -*-
"""Korean patch builder for Bokura no Taiyou: Django & Sabata (ALKJ)."""
import os, sys, json, struct, re, glob, zlib
import numpy as np
import ndspy.rom, ndspy.lz10
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from stfmt import find_block, parse
from codec import J, decode
from kfont import render, to_tiles

WORK = os.path.dirname(HERE)
ROOT = os.path.dirname(WORK)
ROM_IN = os.path.join(ROOT, 'Bokura no Taiyou - Django & Sabata (Japan) (Rev 1).nds')
ROM_OUT = os.path.join(ROOT, 'Bokura no Taiyou - Django & Sabata (Korean).nds')
FONT_TTF = os.path.join(ROOT, 'NanumSquareNeo-dEb.ttf')
FONT_SIZE = 13
FONT_FILES = (2165, 2166)
LAYOUT_FILES = ('0439','0444','0452','0458','0464','0466','0476','0424','0341','0487','0421','0477')
NGLYPH = 0x701

# glyphs kept as-is (punctuation, symbols, latin, digits, special)
KEEP_CHARS = set('■。、～ー…✚・：；「」＋×℃℉↑↓→←★♥♪ⅠⅡⅢ＝※○△□Œœ'
                 'ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺ［］（）＊＆'
                 'ａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ！？．，’／０１２３４５６７８９÷−')
KEEP_IDX = {i for i, c in J.items() if c in KEEP_CHARS} | {0, 0x6FF} | {256 * k for k in range(7)}
# char -> glyph for kept symbols when written in translations
SYM = {}
for i, c in sorted(J.items()):
    if i in KEEP_IDX and c not in SYM:
        SYM[c] = i
FREE = [i for i in range(1, NGLYPH) if i not in KEEP_IDX]


def load_translations():
    tr = {}
    for fn in sorted(glob.glob(os.path.join(WORK, 'tr', 'ko_*.json'))):
        for e in json.load(open(fn, encoding='utf-8')):
            if e.get('ko'):
                tr[e['id']] = e['ko']
    return tr


TAG = re.compile(r'(<[^>]*>|\{[0-9A-F]{3}\})')


def collect_syllables(texts):
    s = set()
    for t in texts:
        for part in TAG.split(t):
            if TAG.fullmatch(part or 'x'):
                continue
            for ch in part:
                if '가' <= ch <= '힣' or ('ㄱ' <= ch <= 'ㆎ'):
                    s.add(ch)
    return sorted(s)


def encode(text, cmap):
    out = bytearray()
    for part in TAG.split(text):
        if not part:
            continue
        m = re.fullmatch(r'\{([0-9A-F]{3})\}', part)
        if m:
            g = int(m.group(1), 16); out += bytes([0x80 | g >> 8, g & 0xFF]); continue
        if part.startswith('<') and part.endswith('>'):
            out += part.encode('ascii'); continue
        for ch in part:
            if ch == '\n':
                out.append(0x0A)
            elif ch in cmap:
                g = cmap[ch]; out += bytes([0x80 | g >> 8, g & 0xFF])
            elif ch in SYM:
                g = SYM[ch]; out += bytes([0x80 | g >> 8, g & 0xFF])
            elif ord(ch) < 0x80:
                out.append(ord(ch))
            else:
                raise ValueError('cannot encode %r in %r' % (ch, text))
    return bytes(out)


def rebuild_st(d, newmap):
    """d: decompressed st data. newmap: orig bytes -> new bytes."""
    d = bytearray(d)
    P = find_block(d)
    ts, tab, base, size = parse(d, P)
    spans = {}
    for t in tab:
        if t >> 24 != 0x80:
            continue
        o = t & 0xFFFFFF
        if o not in spans:
            e = d.index(b'\0', base + o)
            spans[o] = bytes(d[base + o:e])
    # free regions
    ivs = sorted((o, o + len(s) + 1) for o, s in spans.items())
    free = []
    for a, b in ivs:
        if free and a <= free[-1][1]:
            free[-1][1] = max(free[-1][1], b)
        else:
            free.append([a, b])
    for a, b in free:
        d[base + a:base + b] = bytes(b - a)
    # unique new strings
    newstr = {}
    for o, s in spans.items():
        newstr[o] = newmap.get(s, s)
    uniq = {}
    for o, n in newstr.items():
        uniq.setdefault(n, []).append(o)
    order = sorted(uniq, key=lambda n: -len(n))
    placed = {}
    overflow = []
    for n in order:
        need = len(n) + 1
        for fr in free:
            if fr[1] - fr[0] >= need:
                placed[n] = fr[0]
                d[base + fr[0]:base + fr[0] + len(n)] = n
                fr[0] += need
                break
        else:
            overflow.append(n)
    if overflow:
        return None, sum(len(n) + 1 for n in overflow)
    remap = {}
    for n, os_ in uniq.items():
        for o in os_:
            remap[o] = placed[n]
    for k, t in enumerate(tab):
        if t >> 24 == 0x80:
            struct.pack_into('<I', d, ts + 4 * k, 0x80000000 | remap[t & 0xFFFFFF])
    return bytes(d), 0


def st_pack(orig, dec):
    o1, o2 = struct.unpack_from('<II', orig, 4)
    hdr = bytearray(orig[:o2])
    for k in range(5):
        struct.pack_into('<II', hdr, 8 + 8 * k, o2, len(dec))
    comp = ndspy.lz10.compress(dec)
    return bytes(hdr) + comp


def st_unpack(orig):
    o2 = struct.unpack_from('<I', orig, 8)[0]
    return ndspy.lz10.decompress(orig[o2:])


def main(extra=None):
    master = json.load(open(os.path.join(WORK, 'tr', 'master.json'), encoding='utf-8'))
    tr = load_translations()
    if extra:
        tr.update(extra)
    syl = collect_syllables(tr.values())
    if len(syl) > len(FREE):
        raise SystemExit('too many syllables: %d > %d' % (len(syl), len(FREE)))
    cmap = {ch: FREE[k] for k, ch in enumerate(syl)}
    print('translated %d strings, %d syllables (free slots %d)' % (len(tr), len(syl), len(FREE)))
    newmap = {}
    for e in master:
        if e['id'] in tr:
            newmap[bytes.fromhex(e['hex'])] = encode(tr[e['id']], cmap)
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM_IN)
    # font
    for fid in FONT_FILES:
        pass
    tbl = bytearray(rom.files[76]); fd = bytearray(rom.files[78])
    glyphs = {g: to_tiles(render(ch, FONT_TTF, FONT_SIZE)) for ch, g in cmap.items()}
    for idx in FONT_FILES:
        h, off, cs, ds = struct.unpack_from('<4I', tbl, idx * 16)
        assert cs == ds
        f = bytearray(fd[off:off + cs])
        for g, data in glyphs.items():
            f[0x260C + g * 0x80:0x260C + g * 0x80 + 0x80] = data
        fd[off:off + cs] = f
    # replaced graphics (same size, uncompressed entries)
    gdir = os.path.join(WORK, 'gfx')
    LATE = {}
    for fn in sorted(os.listdir(gdir)) if os.path.isdir(gdir) else []:
        idx = int(fn[:4]); data = open(os.path.join(gdir, fn), 'rb').read()
        h, off, cs, ds = struct.unpack_from('<4I', tbl, idx * 16)
        if cs == ds:
            if len(data) != cs:
                continue
            fd[off:off + cs] = data
        else:
            comp = ndspy.lz10.compress(data)
            blob = bytes(fd[off:off + 4]) + comp
            if len(blob) <= ((cs + 0x1FF) & ~0x1FF):
                fd[off:off + len(blob)] = blob
                struct.pack_into('<4I', tbl, idx * 16, h, off, len(blob), len(data))
            else:
                LATE[idx] = (blob, len(data))
    # sprite label chunks appended to archive 0002, then rebuild filedata
    import pickle
    cpk = os.path.join(WORK, 'gfx_chunks.pkl')
    repl = {}
    if os.path.exists(cpk):
        chunks = pickle.load(open(cpk, 'rb'))
        h, off, cs, ds = struct.unpack_from('<4I', tbl, 2 * 16)
        arc = bytearray(fd[off:off + cs])
        for ci, data in chunks.items():
            c_, s_, o_ = struct.unpack_from('<3I', arc, 4 + 12 * ci)
            assert len(data) == s_
            arc[o_:o_ + s_] = data
        arc2 = bytes(arc)
        repl[2] = arc2
    for fn in sorted(os.listdir(gdir)) if os.path.isdir(gdir) else []:
        if fn[:4] in LAYOUT_FILES:
            repl[int(fn[:4])] = open(os.path.join(gdir, fn), 'rb').read()
    for i, (blob, ds2) in LATE.items():
        h, off, cs, ds = struct.unpack_from('<4I', tbl, i * 16)
        fd += bytes(-len(fd) % 0x200)
        struct.pack_into('<4I', tbl, i * 16, h, len(fd), len(blob), ds2)
        fd += blob
    for i, data in sorted(repl.items()):
        h, off, cs, ds = struct.unpack_from('<4I', tbl, i * 16)
        if len(data) <= ((cs + 0x1FF) & ~0x1FF) and cs == ds:
            fd[off:off + len(data)] = data
            struct.pack_into('<4I', tbl, i * 16, h, off, len(data), len(data))
        else:
            fd += bytes(-len(fd) % 0x200)
            struct.pack_into('<4I', tbl, i * 16, h, len(fd), len(data), len(data))
            fd += data
    rom.files[76] = bytes(tbl)
    rom.files[78] = bytes(fd)
    # stage scripts
    bad = []
    for i in range(130, 205):
        name = rom.filenames.filenameOf(i)
        orig = rom.files[i]
        dec = st_unpack(orig)
        if find_block(dec) is None:
            continue
        nd, ov = rebuild_st(dec, newmap)
        if nd is None:
            bad.append((name, ov)); continue
        if nd != dec:
            p = st_pack(orig, nd)
            p += bytes(-len(p) % 4)
            rom.files[i] = p
    if bad:
        print('OVERFLOW', bad)
    up = os.path.join(WORK, 'gfx_util.bin')
    if os.path.exists(up):
        rom.files[79] = open(up, 'rb').read()
    rom.saveToFile(ROM_OUT)
    json.dump(cmap, open(os.path.join(WORK, 'cmap.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('wrote', ROM_OUT)


if __name__ == '__main__':
    main()
