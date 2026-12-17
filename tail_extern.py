# -*- coding: utf-8 -*-
"""在配额规则上叠加池外信号（近窗尾频/遗漏/日尾），看能否超过 83.26"""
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
# hist 与 ao 尾部对齐
OFF = len(AO) - n
per = [int(H38[i][1]) for i in range(n)]
sp = [int(H38[i][2]) % 10 for i in range(n)]
pms = [set(int(v) % 10 for v in str(H38[i][3]).split()) for i in range(n)]
C24 = [counts(H24[i][3]) for i in range(n)]
C28 = [counts(H28[i][3]) for i in range(n)]
C38 = [counts(H38[i][3]) for i in range(n)]
dayw = [int(AO[OFF + i]['date'].split('-')[2]) % 10 for i in range(n)]
wkd = [datetime.date.fromisoformat(AO[OFF + i]['date']).weekday() for i in range(n)]
tailcnt = []
for i in range(n):
    c = [0] * 10
    for v in AO[OFF + i]['nums'] + [AO[OFF + i]['sp']]:
        c[v % 10] += 1
    tailcnt.append(c)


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


def extern(i, kind):
    """池外信号：返回 10 维标准化分数"""
    if kind == 'freq10':
        lo = max(0, i - 10)
        c = [sum(tailcnt[t][d] for t in range(lo, i)) for d in range(10)]
        return zs([float(x) for x in c])
    if kind == 'freq30':
        lo = max(0, i - 30)
        c = [sum(tailcnt[t][d] for t in range(lo, i)) for d in range(10)]
        return zs([float(x) for x in c])
    if kind == 'miss':
        m = []
        for d in range(10):
            k = 0
            t = i - 1
            while t >= 0 and sp[t] != d:
                k += 1
                t -= 1
                if k > 40:
                    break
            m.append(min(k, 40))
        return zs([float(x) for x in m])
    if kind == 'dayw':
        v = [1.0 if dayw[i] == d else 0.0 for d in range(10)]
        return v
    if kind == 'wkd':
        return [1.0 if wkd[i] == d % 7 else 0.0 for d in range(10)]
    raise ValueError(kind)


def run(kind, beta):
    hit = 0
    tot = 0
    for i in range(300, n):
        tb = prior(per[i] % 10, pms[i], i)
        a, b, c = C24[i], C28[i], C38[i]
        s = [W[0] * a[q] + W[1] * b[q] + W[2] * c[q] for q in range(10)]
        ex = extern(i, kind)
        s = [s[q] + beta * ex[q] for q in range(10)]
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
    print('配额基线      %.2f%%' % run('dayw', 0.0))
    for kind in ('freq10', 'freq30', 'miss', 'weekdayw' if False else 'wkd', 'dayw'):
        for beta in (200, 400, 800, 1600):
            print('%-8s beta=%5d  %.2f%%' % (kind, beta, run(kind, beta)))
