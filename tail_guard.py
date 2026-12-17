# -*- coding: utf-8 -*-
"""配额结构加守卫：24 池过于平坦时退回总分排序"""
import json
import tail_struct2 as T

K = 7


def run(guard_th):
    F = []
    for i in range(300, T.n):
        tb = T.prior(T.per[i] % 10, T.pms[i], i)
        a, b, c = T.C24[i], T.C28[i], T.C38[i]
        s = T.sc_total(a, b, c)
        top24 = sorted(range(10), key=lambda q: (-a[q], -tb[q], q))
        guard_ok = (guard_th is None) or (a[top24[4]] >= guard_th)
        chosen = []
        if guard_ok:
            for cc, q in ((a, 5), (b, 1)):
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


for th in (None, 2, 3, 4):
    r = run(th)
    print('guard=%s 全%6.2f 前半%6.2f 后半%6.2f 最差块%6.2f 留出%6.2f' % (
        str(th), r[0], r[1], r[2], r[3], r[4]))
