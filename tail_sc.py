# -*- coding: utf-8 -*-
"""期尾专项：把「尾密度=号码计数」换成/混合「尾质量=该尾内 38 池号码的引擎分」。
dump38 提供每期 49 码的 sc 与 pool 标记。尾部对齐 m38 hist。
"""
import json
import numpy as np

Q24, Q28, GUARD, K = 5, 1, 3, 7
D = json.load(open('/tmp/dump38.json', encoding='utf-8'))
T = len(D) // 49
SCt = np.array([[D[i * 49 + j]['sc'] for j in range(49)] for i in range(T)], dtype=np.float64)
PLt = np.array([[D[i * 49 + j]['pool'] for j in range(49)] for i in range(T)], dtype=np.int8)
Yt = np.array([[D[i * 49 + j]['hit'] for j in range(49)] for i in range(T)], dtype=np.int8)
CC = np.array([D[j]['c'] for j in range(49)])
SPdump = np.array([CC[np.argmax(Yt[i])] if Yt[i].sum() else 0 for i in range(T)])

def counts(s):
    c = [0] * 10
    for v in str(s).split():
        c[int(v) % 10] += 1
    return c

M38 = json.load(open('m38_auto.json', encoding='utf-8'))['hist']
M28 = json.load(open('m28_tail.json', encoding='utf-8'))['hist']
M24 = json.load(open('m24_tail.json', encoding='utf-8'))['hist']
n = min(len(M38), len(M28), len(M24))
print('hist', n, 'dump', T)
# 尾部对齐检查：最后一块特码应与 hist 末条一致
print('末块特码', int(SPdump[-1]), 'hist末条特码', M38[-1][2], 'n-1块特码', int(SPdump[n-1]))
# dump 前 n 块为历史（最后 1 块是待开期），块 i 直接对应 hist 第 i 期
assert int(SPdump[n-1]) == int(M38[-1][2]), '块对齐失败'
OFF = 0

sp = [int(M38[i][2]) % 10 for i in range(n)]
per = [int(M38[i][1]) for i in range(n)]
pmsets = [set(int(v) % 10 for v in str(M38[i][3]).split()) for i in range(n)]
C24 = [counts(M24[i][3]) for i in range(n)]
C28 = [counts(M28[i][3]) for i in range(n)]
C38 = [counts(M38[i][3]) for i in range(n)]

def tailq(i, mode):
    """该期 38 池号码的引擎分按尾聚合，越大越好"""
    k = i + OFF
    sc = SCt[k]
    pol = PLt[k]
    v = np.full(10, -9.0)
    for j, c in enumerate(CC):
        if not pol[j]:
            continue
        t = int(c) % 10
        s = -sc[j]          # sc 越小越好 → 取负变越大越好
        if mode == 'max':
            v[t] = max(v[t], s)
        elif mode == 'sum':
            v[t] = (v[t] if v[t] > -8 else 0.0) + s
        elif mode == 'mean':
            v[t] = max(v[t], s)
    return v

TAILMAX = [tailq(i, 'max') for i in range(n)]
TAILSUM = [tailq(i, 'sum') for i in range(n)]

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

W = (300, 200, 45)

def pick(i, tb, wq=0.0, qualf=None, mode='none'):
    s24, s28, s38 = C24[i], C28[i], C38[i]
    if mode != 'none' and qualf is not None:
        q = zs([float(x) for x in qualf[i]])   # 尾质量 z
        s24 = [s24[t] + wq * q[t] for t in range(10)]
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

def run(wq=0.0, qualf=None, mode='none', start=300):
    hit = 0
    for i in range(start, n):
        tb = base_prior(per[i] % 10, pmsets[i], i)
        order = pick(i, tb, wq, qualf, mode)
        hit += 1 if sp[i] in order[:K] else 0
    return round(hit * 100.0 / (n - start), 2), hit

print('BASE', run())
for wq in (0.1, 0.2, 0.4, 0.8, 1.5):
    print('质量max 混合 wq=%.1f' % wq, run(wq, TAILMAX, 'q')[0])
for wq in (0.1, 0.2, 0.4, 0.8, 1.5):
    print('质量sum 混合 wq=%.1f' % wq, run(wq, TAILSUM, 'q')[0])
