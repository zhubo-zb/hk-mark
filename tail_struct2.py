# -*- coding: utf-8 -*-
"""尾层结构第二波：池内归一密度 / z 分 / 跨池交集 / Borda 秩和"""
import json

K = 7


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
per = [int(H38[i][1]) for i in range(n)]
sp = [int(H38[i][2]) % 10 for i in range(n)]
pms = [set(int(v) % 10 for v in str(H38[i][3]).split()) for i in range(n)]
C24 = [counts(H24[i][3]) for i in range(n)]
C28 = [counts(H28[i][3]) for i in range(n)]
C38 = [counts(H38[i][3]) for i in range(n)]
SZ = (24, 28, 38)
W = (300, 200, 45)


def zs(v):
    m = sum(v) / 10.0
    d = (sum((x - m) ** 2 for x in v) / 10.0) ** 0.5
    return [(x - m) / d if d > 1e-12 else 0.0 for x in v]


def prior(qg, pmset, upto):
    qc = [0.0] * 10
    qt = 0
    pc = [0.0, 0.0]
    pt = [0, 0]
    for j in range(upto):
        if per[j] % 10 == qg:
            qc[sp[j]] += 1.0
            qt += 1
        b = 1 if sp[j] in pms[j] else 0
        pc[b] += 1.0
        pt[b] += 1
    zq = zs([(qc[t] + 1.0) / (qt + 10.0) if qt else 0.1 for t in range(10)])
    zp = zs([(pc[1 if t in pmset else 0] + 1.0) / (pt[1 if t in pmset else 0] + 10.0)
             if pt[1 if t in pmset else 0] else 0.1 for t in range(10)])
    return [zq[t] + zp[t] for t in range(10)]


def sc_total(C24i, C28i, C38i):
    return [W[0] * C24i[q] + W[1] * C28i[q] + W[2] * C38i[q] for q in range(10)]


def run(mode, param=0):
    hit = 0
    tot = 0
    for i in range(300, n):
        tb = prior(per[i] % 10, pms[i], i)
        a, b, c = C24[i], C28[i], C38[i]
        s = sc_total(a, b, c)
        if mode == 'base':
            order = sorted(range(10), key=lambda q: (-s[q], -tb[q], q))
        elif mode == 'density':
            d = [W[0] * a[q] / SZ[0] + W[1] * b[q] / SZ[1] + W[2] * c[q] / SZ[2] for q in range(10)]
            order = sorted(range(10), key=lambda q: (-d[q], -tb[q], q))
        elif mode == 'zpool':
            za, zb, zc = zs([float(x) for x in a]), zs([float(x) for x in b]), zs([float(x) for x in c])
            d = [W[0] * za[q] + W[1] * zb[q] + W[2] * zc[q] for q in range(10)]
            order = sorted(range(10), key=lambda q: (-d[q], -tb[q], q))
        elif mode == 'borda':
            # 秩和：每池内按 count 排名，求和（越小越好）
            ra = {t: k for k, t in enumerate(sorted(range(10), key=lambda q: (-a[q], q)))}
            rb = {t: k for k, t in enumerate(sorted(range(10), key=lambda q: (-b[q], q)))}
            rc = {t: k for k, t in enumerate(sorted(range(10), key=lambda q: (-c[q], q)))}
            d = [ra[q] + rb[q] + rc[q] for q in range(10)]
            order = sorted(range(10), key=lambda q: (d[q], -s[q], -tb[q], q))
        elif mode == 'inter':
            # 至少出现在 k 个池的前 m 名里，其余按总分补
            m, k = param
            tops = []
            for pool in (a, b, c):
                tops.append(set(sorted(range(10), key=lambda q: (-pool[q], q))[:m]))
            qualified = [q for q in range(10) if sum(1 for t in tops if q in t) >= k]
            qualified.sort(key=lambda q: (-s[q], -tb[q], q))
            order = qualified[:K]
            for q in sorted(range(10), key=lambda q: (-s[q], -tb[q], q)):
                if len(order) >= K:
                    break
                if q not in order:
                    order.append(q)
        else:
            raise ValueError(mode)
        hit += 1 if sp[i] in order[:K] else 0
        tot += 1
    return round(hit * 100.0 / tot, 2)


if __name__ == '__main__':
    print('base         ', run('base'))
    print('density      ', run('density'))
    print('zpool        ', run('zpool'))
    print('borda        ', run('borda'))
    for m in (3, 4, 5):
        for k in (2, 3):
            print(f'inter m={m} k={k}  ', run('inter', (m, k)))
