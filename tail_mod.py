# -*- coding: utf-8 -*-
"""期号周期条件（mod2 / mod3 / mod5 / 组合）作为追加先验，含分段验证"""
import json
import datetime

K = 7
GUARD = 3
W = (300, 200, 45)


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
AO = json.load(open('ao_draws.json', encoding='utf-8'))
OFF = len(AO) - n
per = [int(H38[i][1]) for i in range(n)]
sp = [int(H38[i][2]) % 10 for i in range(n)]
pms = [set(int(v) % 10 for v in str(H38[i][3]).split()) for i in range(n)]
C24 = [counts(H24[i][3]) for i in range(n)]
C28 = [counts(H28[i][3]) for i in range(n)]
C38 = [counts(H38[i][3]) for i in range(n)]


def zs(v):
    m = sum(v) / 10.0
    d = (sum((x - m) ** 2 for x in v) / 10.0) ** 0.5
    return [(x - m) / d if d > 1e-12 else 0.0 for x in v]


def zcond(i, keyfn):
    c = [0.0] * 10
    t = 0
    for j in range(i):
        if keyfn(j) == keyfn(i):
            c[sp[j]] += 1.0
            t += 1
    return zs([(c[q] + 1.0) / (t + 10.0) if t else 0.1 for q in range(10)])


def tb_of(i, mods):
    qg = per[i] % 10
    ps = pms[i]
    qc = [0.0] * 10
    qt = 0
    pc = [0.0, 0.0]
    pt = [0, 0]
    for j in range(i):
        if per[j] % 10 == qg:
            qc[sp[j]] += 1.0
            qt += 1
        b = 1 if sp[j] in pms[j] else 0
        pc[b] += 1.0
        pt[b] += 1
    zq = zs([(qc[q] + 1.0) / (qt + 10.0) if qt else 0.1 for q in range(10)])
    zp = zs([(pc[1 if q in ps else 0] + 1.0) / (pt[1 if q in ps else 0] + 10.0)
             if pt[1 if q in ps else 0] else 0.1 for q in range(10)])
    tot = [zq[q] + zp[q] for q in range(10)]
    for m in mods:
        z2 = zcond(i, lambda j, m=m: per[j] % m)
        tot = [tot[q] + z2[q] for q in range(10)]
    return tot


def flags(mods):
    F = []
    for i in range(300, n):
        tb = tb_of(i, mods)
        a, b, c = C24[i], C28[i], C38[i]
        s = [W[0] * a[q] + W[1] * b[q] + W[2] * c[q] for q in range(10)]
        top24 = sorted(range(10), key=lambda q: (-a[q], -tb[q], q))
        chosen = []
        if a[top24[4]] >= GUARD:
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
        F.append(1 if sp[i] in chosen[:K] else 0)
    return F


def stat(F, tag):
    L = len(F)
    f = lambda a, b: sum(F[a:b]) * 100.0 / (b - a)
    B6 = [(round(j * L / 6), round((j + 1) * L / 6)) for j in range(6)]
    print('%-24s 全%6.2f 前半%6.2f 后半%6.2f 最差%6.2f 留出%6.2f' % (
        tag, sum(F) * 100.0 / L, f(0, L // 2), f(L // 2, L), min(f(*x) for x in B6), f(L - 364, L)))


if __name__ == '__main__':
    stat(flags(()), '现行')
    for mods in ((2,), (3,), (5,), (2, 3), (2, 5), (3, 5), (7,), (2, 3, 5)):
        stat(flags(mods), '追加 mod' + '+'.join(str(m) for m in mods))
