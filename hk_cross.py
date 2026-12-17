# -*- coding: utf-8 -*-
"""跨彩维度实验：香港六合彩（hk_draws）最近一期特尾/特码/生肖/波色 作为澳彩当期尾层与号码层先验。
对齐：对每期澳彩（日期 D），取港彩中 date<=D 的最后一期。
样本：仅澳彩在港彩覆盖区间内的期（807 天，2020-09 起）。
"""
import json
import bisect

W = (300, 200, 45)
K = 7
GUARD = 3
Q24, Q28 = 5, 1

def counts(s):
    c = [0] * 10
    for v in str(s).split():
        c[int(v) % 10] += 1
    return c

M38 = json.load(open('m38_auto.json', encoding='utf-8'))
M28 = json.load(open('m28_tail.json', encoding='utf-8'))
M24 = json.load(open('m24_tail.json', encoding='utf-8'))
H38, H28, H24 = M38['hist'], M28['hist'], M24['hist']
n = min(len(H38), len(H28), len(H24))
sp = [int(H38[i][2]) % 10 for i in range(n)]
spn = [int(H38[i][2]) for i in range(n)]
per = [int(H38[i][1]) for i in range(n)]
pmsets = [set(int(v) % 10 for v in str(H38[i][3]).split()) for i in range(n)]
C24 = [counts(H24[i][3]) for i in range(n)]
C28 = [counts(H28[i][3]) for i in range(n)]
C38 = [counts(H38[i][3]) for i in range(n)]

AO = json.load(open('ao_draws.json', encoding='utf-8'))
DATES = [str(AO[len(AO) - n + i]['date']) for i in range(n)]
HK = json.load(open('hk_draws.json', encoding='utf-8'))
HK = sorted([r for r in HK if r['date'] >= '2020-03-01'], key=lambda r: r['date'])
HKD = [r['date'] for r in HK]
HKSP = [int(r['sp']) for r in HK]

def hk_prev(dstr):
    j = bisect.bisect_right(HKD, dstr) - 1
    if j < 0:
        return None
    return HKSP[j]

RED = {1, 2, 7, 8, 12, 13, 18, 19, 23, 24, 29, 30, 34, 35, 40, 45, 46}
BLUE = {3, 4, 9, 10, 14, 15, 20, 25, 26, 31, 36, 37, 41, 42, 47, 48}

def zs(v):
    m = sum(v) / 10.0
    d = (sum((x - m) ** 2 for x in v) / 10.0) ** 0.5
    return [(x - m) / d if d > 1e-12 else 0.0 for x in v]

HKS = [hk_prev(DATES[i]) for i in range(n)]
COVER = [i for i in range(n) if HKS[i] is not None]
print('可比期数', len(COVER), '起', DATES[COVER[0]] if COVER else None)

def base_prior(qg, pmset, upto):
    qc = [0.0] * 10; qt = 0
    ec = [0.0] * 10; et = 0
    pc = [0.0, 0.0]; pt = [0, 0]
    par = per[upto] % 2 if upto < len(per) else 0
    for j in range(upto):
        if per[j] % 10 == qg:
            qc[sp[j]] += 1.0; qt += 1
        if per[j] % 2 == par:
            ec[sp[j]] += 1.0; et += 1
        b = 1 if sp[j] in pmsets[j] else 0
        pc[b] += 1.0; pt[b] += 1
    zq = zs([(qc[t] + 1.0) / (qt + 10.0) if qt else 0.1 for t in range(10)])
    ze = zs([(ec[t] + 1.0) / (et + 10.0) if et else 0.1 for t in range(10)])
    zp = zs([(pc[1 if t in pmset else 0] + 1.0) / (pt[1 if t in pmset else 0] + 10.0)
             if pt[1 if t in pmset else 0] else 0.1 for t in range(10)])
    return [zq[t] + ze[t] + zp[t] for t in range(10)]

def pick(s24, s28, s38, tb):
    s = [W[0] * s24[t] + W[1] * s28[t] + W[2] * s38[t] for t in range(10)]
    chosen = []
    top24 = sorted(range(10), key=lambda x: (-s24[x], -tb[x], x))
    if s24[top24[4]] >= GUARD:
        for c, quota in ((s24, Q24), (s28, Q28)):
            for t in sorted(range(10), key=lambda x: (-c[x], -tb[x], x)):
                if quota <= 0:
                    break
                if t not in chosen:
                    chosen.append(t); quota -= 1
    for t in sorted(range(10), key=lambda x: (-s[x], -tb[x], x)):
        if len(chosen) >= 10:
            break
        if t not in chosen:
            chosen.append(t)
    return chosen

def run(kind=None, w=0.0, alpha=1.0):
    """kind: hktail(港特尾) / hkcolor(港特波色) / hkpar(港特单双) / hkzod(港特生肖)"""
    nst = {'hktail': 10, 'hkcolor': 3, 'hkpar': 2, 'hkzod': 12}[kind] if kind else 1
    cnt = [[0.0] * 10 for _ in range(nst)]
    hit = 0; tot = 0
    for i in range(300, n):
        if i not in COVER:
            continue
        if kind:
            hs = HKS[i]
            st = {'hktail': hs % 10,
                  'hkcolor': 0 if hs in RED else (1 if hs in BLUE else 2),
                  'hkpar': hs % 2,
                  'hkzod': (hs - 1) % 12}[kind]
            row = cnt[st]
            s = sum(row)
            p = [(row[t] + alpha) / (s + alpha * 10) for t in range(10)]
            tb = [base_prior(per[i] % 10, pmsets[i], i)[t] + w * zs(p)[t] for t in range(10)]
        else:
            tb = base_prior(per[i] % 10, pmsets[i], i)
        order = pick(C24[i], C28[i], C38[i], tb)
        hit += 1 if sp[i] in order[:K] else 0
        tot += 1
        if kind:
            hs = HKS[i]
            st = {'hktail': hs % 10,
                  'hkcolor': 0 if hs in RED else (1 if hs in BLUE else 2),
                  'hkpar': hs % 2,
                  'hkzod': (hs - 1) % 12}[kind]
            cnt[st][sp[i]] += 1.0
    return round(hit * 100.0 / tot, 2), hit, tot

print('可比段基线', run())
for kind in ('hktail', 'hkcolor', 'hkpar', 'hkzod'):
    for w in (0.2, 0.5, 1.0):
        print('%-8s w=%.1f' % (kind, w), run(kind, w)[0])
