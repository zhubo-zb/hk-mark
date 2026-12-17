# -*- coding: utf-8 -*-
"""期尾专项第三轮：量纲与配位结构改造（此前未试）
N1 三池计数各自 z 标准化后再融合（现有做法是原始计数相加，三池量纲不同）
N2 配额结构改为三段：强尾定额 + 次池定额 + 补位，扫 3~5 强尾
N3 配额加"跨池确认"：24 池前 5 的尾若在 38 池计数为 0 则跳过
口径：1864 期（第 300 期起）。
"""
import json

K, GUARD = 7, 3

def counts(s):
    c = [0] * 10
    for v in str(s).split():
        c[int(v) % 10] += 1
    return c

M38 = json.load(open('m38_auto.json', encoding='utf-8'))['hist']
M28 = json.load(open('m28_tail.json', encoding='utf-8'))['hist']
M24 = json.load(open('m24_tail.json', encoding='utf-8'))['hist']
n = min(len(M38), len(M28), len(M24))
sp = [int(M38[i][2]) % 10 for i in range(n)]
per = [int(M38[i][1]) for i in range(n)]
pmsets = [set(int(v) % 10 for v in str(M38[i][3]).split()) for i in range(n)]
C24 = [counts(M24[i][3]) for i in range(n)]
C28 = [counts(M28[i][3]) for i in range(n)]
C38 = [counts(M38[i][3]) for i in range(n)]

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

def pick_norm(i, tb, W, q24, q28, need38=False):
    s24, s28, s38 = C24[i], C28[i], C38[i]
    z24, z28, z38 = zs(s24), zs(s28), zs(s38)
    s = [W[0] * z24[t] + W[1] * z28[t] + W[2] * z38[t] for t in range(10)]
    chosen = []
    if s24[sorted(range(10), key=lambda x: -s24[x])[4]] >= GUARD:
        for c, quota in ((z24, q24), (z28, q28)):
            for t in sorted(range(10), key=lambda x: (-c[x], -tb[x], x)):
                if quota <= 0:
                    break
                if need38 and t not in chosen and s38[t] == 0:
                    continue
                if t not in chosen:
                    chosen.append(t); quota -= 1
    for t in sorted(range(10), key=lambda x: (-s[x], -tb[x], x)):
        if len(chosen) >= 10:
            break
        if t not in chosen:
            chosen.append(t)
    return chosen

def run(W=(0.5, 0.3, 0.2), q24=5, q28=1, need38=False, start=300):
    hit = 0
    for i in range(start, n):
        tb = base_prior(per[i] % 10, pmsets[i], i)
        order = pick_norm(i, tb, W, q24, q28, need38)
        hit += 1 if sp[i] in order[:K] else 0
    return round(hit * 100.0 / (n - start), 2), hit

print('z 融合')
for W in [(0.5, 0.3, 0.2), (0.4, 0.4, 0.2), (0.6, 0.25, 0.15), (0.5, 0.2, 0.3), (0.33, 0.33, 0.33),
          (0.7, 0.2, 0.1), (0.45, 0.35, 0.2)]:
    print('W=%s' % (W,), run(W)[0])
print('三段配额')
for q in [(4, 2, 1), (3, 2, 2), (5, 2, 0), (4, 3, 0), (6, 1, 0)]:
    print('q24=%d q28=%d' % (q[0], q[1]), run((0.5, 0.3, 0.2), q[0], q[1])[0])
print('跨池确认')
for q in [(5, 1), (4, 2)]:
    print('q=%s 需38池非零' % (q,), run((0.5, 0.3, 0.2), q[0], q[1], True)[0])
