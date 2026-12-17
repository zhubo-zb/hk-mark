# -*- coding: utf-8 -*-
"""配额网格 × 守卫（24 池第 5 名计数 >= th 才启用配额）"""
import json
import tail_struct2 as T

K = 7


def run(q24, q28, th):
    F = []
    for i in range(300, T.n):
        tb = T.prior(T.per[i] % 10, T.pms[i], i)
        a, b, c = T.C24[i], T.C28[i], T.C38[i]
        s = T.sc_total(a, b, c)
        top24 = sorted(range(10), key=lambda q: (-a[q], -tb[q], q))
        useq = (th is None) or (a[top24[q24 - 1]] >= th)
        chosen = []
        if useq:
            for cc, q in ((a, q24), (b, q28)):
                for t in sorted(range(10), key=lambda x: (-cc[x], -tb[x], x)):
                    if q <= 0:
                        break
                    if t not in chosen:
                        chosen.append(t)
                        q -= 1
        for t in sorted(range(10), key=lambda x: (-s[x], -tb[x], x)):
            if len(chosen) >= K:
                break
            if t not in chosen:
                chosen.append(t)
        F.append(1 if T.sp[i] in chosen[:K] else 0)
    L = len(F)
    f = lambda x, y: sum(F[x:y]) * 100.0 / (y - x)
    B6 = [(round(j * L / 6), round((j + 1) * L / 6)) for j in range(6)]
    return sum(F) * 100.0 / L, f(0, L // 2), f(L // 2, L), min(f(*z) for z in B6), f(L - 364, L)


rows = []
for q24, q28 in ((5, 1), (4, 1), (5, 0), (4, 2), (3, 1), (3, 2), (6, 1), (5, 2), (2, 2)):
    for th in (None, 2, 3):
        r = run(q24, q28, th)
        rows.append((r[0], q24, q28, th, r))
rows.sort(key=lambda x: -x[0])
for rate, q24, q28, th, r in rows[:10]:
    print('q%d/%d guard=%s 全%6.2f 前半%6.2f 后半%6.2f 最差%6.2f 留出%6.2f' % (
        q24, q28, str(th), r[0], r[1], r[2], r[3], r[4]))
