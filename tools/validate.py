# -*- coding: utf-8 -*-
"""python validate.py XX  -> checks tr/ko_XX.json against tr/src_XX.json"""
import json, re, sys, os
TR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tr')
TAG = re.compile(r'<[^>]*>|\{[0-9A-F]{3}\}')
ALLOWED_SYM = set('「」・～ー…★♥♪※○△□＋×↑↓→←ⅠⅡⅢ＝℃。、：；ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ０１２３４５６７８９！？．，’／÷−［］（）＊＆')


def width(s):
    w = 0
    for part in re.split(r'(<[^>]*>|\{[0-9A-F]{3}\})', s):
        if not part:
            continue
        if part in ('<NAMES>', '<NAMED>'):
            w += 6
        elif part == '{6FF}':
            w += 2
        elif part.startswith('<') or part.startswith('{'):
            pass
        else:
            w += sum(1 if ord(c) < 0x80 else 2 for c in part)
    return w


def check(src, ko):
    errs = []
    sm = {e['id']: e['jp'] for e in src}
    km = {e['id']: e.get('ko', '') for e in ko}
    for i in sm:
        if i not in km or not km[i]:
            errs.append((i, 'missing'))
            continue
        j, k = sm[i], km[i]
        jt = [t for t in TAG.findall(j) if t.startswith('<') or t == '{6FF}']
        kt = [t for t in TAG.findall(k)]
        if jt != kt:
            errs.append((i, 'tags differ: %s vs %s' % (jt, kt)))
        body = TAG.sub('', k)
        for c in body:
            if c == '\n' or ('가' <= c <= '힣') or (0x20 <= ord(c) < 0x7f and c not in '<>{}') or c in ALLOWED_SYM:
                continue
            errs.append((i, 'bad char %r' % c))
            break
        jl = j.split('\n'); kl = k.split('\n')
        if len(jl) > 1 or len(kl) > 1:
            if len(kl) > max(len(jl), 1) or len(kl) > 3 and len(jl) <= 3:
                errs.append((i, 'too many lines %d>%d' % (len(kl), len(jl))))
            lim = 30
            if '<CHOICE' in j:
                lim = max(width(x) for x in jl) + 2
            for x in kl:
                if width(x) > max(lim, 30):
                    errs.append((i, 'line too wide %d: %s' % (width(x), x)))
        else:
            jw = width(j)
            if width(k) > max(jw + 2, int(jw * 1.05)):
                errs.append((i, 'too wide %d>%d' % (width(k), jw)))
    extra = set(km) - set(sm)
    if extra:
        errs.append((None, 'extra ids %s' % sorted(extra)[:10]))
    return errs


if __name__ == '__main__':
    n = sys.argv[1]
    src = json.load(open(os.path.join(TR, 'src_%s.json' % n), encoding='utf-8'))
    ko = json.load(open(os.path.join(TR, 'ko_%s.json' % n), encoding='utf-8'))
    errs = check(src, ko)
    for e in errs[:200]:
        print(e)
    print('%d errors / %d strings' % (len(errs), len(src)))
