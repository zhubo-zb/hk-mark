# -*- coding: utf-8 -*-
"""期尾先验的替换实验：去掉 / 联合条件 / 近窗 / 期号奇偶 / mod7"""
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
wkd = [datetime.date.fromisoformat(AO[OFF + i]['date']).weekday() for i in range(n)]


def zs(v):
    m = sum(v) / 10.0
    d = (sum((x - m) ** 2 for x in v) / 10.0) ** 0.5
    return [(x - m) / d if d > 1e-12 else 0.0 for x in v]


def tb_of(kind, i):
    qg = per[i] % 10
    ps = pms[i]
    if kind == 'none':
        return [0.0] * 10
    qc = [0.0] * 10
    qt = 0
    wc = [0.0] * 10
    wt = 0
    pc = [0.0, 0.0]
    pt = [0, 0]
    lo = 0 if kind != 'recent' else max(0, i - 120)
    for j in range(lo, i):
        same_q = per[j] % 10 == qg
        if same_q:
            qc[sp[j]] += 1.0
            qt += 1
            if kind == 'qs':
                if wkd[j] == wkd[i] or True:
                    wc[sp[j]] += 1.0
                    wt += 1
        b = 1 if sp[j] in pms[j] else 0
        pc[b] += 1.0
        pt[b] += 1
    zq = zs([(qc[t] + 1.0) / (qt + 10.0) if qt else 0.1 for t in range(10)])
    zp = zs([(pc[1 if t in ps else 0] + 1.0) / (pt[1 if t in ps else 0] + 10.0)
             if pt[1 if t in ps else 0] else 0.1 for t in range(10)])
    if kind == 'qonly':
        return zq
    if kind == 'ponly':
        return zp
    if kind == 'qs':
        zc = zs([(wc[t] + 1.0) / (wt + 10.0) if wt else 0.1 for t in range(10)])
        return [zq[t] + zp[t] + zc[t] for t in range(10)]
    if kind == 'parity':
        qc2 = [0.0] * 10
        qt2 = 0
        for j in range(i):
            if (per[j] % 2) == (per[i] % 2):
                qc2[sp[j]] += 1.0
                qt2 += 1
        z2 = zs([(qc2[t] + 1.0) / (qt2 + 10.0) if qt2 else 0.1 for t in range(10)])
        return [zq[t] + zp[t] + z2[t] for t in range(10)]
    if kind == 'mod7':
        qc3 = [0.0] * 10
        qt3 = 0
        for j in range(i):
            if per[j] % 7 == per[i] % 7:
                qc3[sp[j]] += 1.0
                qt3 += 1
        z3 = zs([(qc3[t] + 1.0) / (qt3 + 10.0) if qt3 else 0.1 for t in range(10)])
        return [zq[t] + zp[t] + z3[t] for t in range(10)]
    return [zq[t] + zp[t] for t in range(10)]


def run(kind):
    hit = 0
    tot = 0
    for i in range(300, n):
        tb = tb_of(kind, i)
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
        hit += 1 if sp[i] in chosen[:K] else 0
        tot += 1
    return hit * 100.0 / tot


if __name__ == '__main__':
    for k, name in (('both', '现行(期尾+平码尾)'), ('qonly', '仅期尾'), ('ponly', '仅平码尾'),
                    ('none', '都不用'), ('qs', '期尾+平码尾+星期对齐'),
                    ('parity', '期尾+平码尾+期奇偶'), ('mod7', '期尾+平码尾+期号mod7'),
                    ('recent', '期尾+平码尾(近120期窗)')):
        print('%-22s %.2f%%' % (name, run(k)))
