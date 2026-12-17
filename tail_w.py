# -*- coding: utf-8 -*-
"""期尾专项：三池权重 W 与「当期位置 pos」条件先验扫描。
口径同生产：1864 期（第 300 期起滚动），配额 5/1 + GUARD3 + 期号尾/期奇偶/平码尾裁决。
"""
import json
import numpy as np

Q24, Q28, GUARD, K = 5, 1, 3, 7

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
per = [int(H38[i][1]) for i in range(n)]
pmsets = [set(int(v) % 10 for v in str(H38[i][3]).split()) for i in range(n)]

RECS = json.load(open('recs28_state.json', encoding='utf-8'))
AO = json.load(open('ao_draws.json', encoding='utf-8'))
POSA = [0] * n
if True:
    # recs 与 m38 hist 尾部对齐（末条同为 2026 p349）
    off = len(AO) - n
    poss = [AO[off + i].get('pos') for i in range(n)]
    if all(p is None for p in poss):
        # 退化：按日期在年内的序号推 pos
        import collections
        cnt = collections.Counter()
        for i in range(n):
            d = AO[off + i]['date']
            cnt[d] += 1
    POSA = [int(AO[off + i].get('pos') or (i % 6) + 1) for i in range(n)]

C24 = [counts(H24[i][3]) for i in range(n)]
C28 = [counts(H28[i][3]) for i in range(n)]
C38 = [counts(H38[i][3]) for i in range(n)]

def zs(v):
    m = sum(v) / 10.0
    d = (sum((x - m) ** 2 for x in v) / 10.0) ** 0.5
    return [(x - m) / d if d > 1e-12 else 0.0 for x in v]

def base_prior(qg, pmset, upto):
    qc = [0.0] * 10; qt = 0
    ec = [0.0] * 10; et = 0
    pc = [0.0, 0.0]; pt = [0, 0]
    par = per[upto] % 2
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

def pick(s24, s28, s38, tb, W):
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

def run(W=(300, 200, 45), pospri=0.0, alpha=1.0):
    cnt = [[0.0] * 10 for _ in range(7)]
    hit = 0; tot = 0
    for i in range(300, n):
        tb = base_prior(per[i] % 10, pmsets[i], i)
        if pospri:
            p = POSA[i]
            row = cnt[p]
            sm = sum(row)
            zz = zs([(row[t] + alpha) / (sm + alpha * 10) for t in range(10)])
            tb = [tb[t] + pospri * zz[t] for t in range(10)]
        order = pick(C24[i], C28[i], C38[i], tb, W)
        hit += 1 if sp[i] in order[:K] else 0
        tot += 1
        cnt[POSA[i]][sp[i]] += 1.0
    return round(hit * 100.0 / tot, 2), hit, tot

print('BASE', run())
print('W 扫描')
for W in [(300, 200, 45), (400, 150, 30), (250, 250, 30), (200, 200, 100), (300, 300, 10),
          (350, 150, 45), (300, 150, 45), (300, 200, 20), (450, 100, 45), (150, 300, 45)]:
    print('W=%s' % (W,), run(W)[0])
print('pos 先验')
for w in (0.2, 0.4, 0.6, 1.0):
    print('pos w=%.1f' % w, run(pospri=w)[0])
print('pos 分布', {p: sum(1 for i in range(300, n) if POSA[i] == p) for p in range(7)})
