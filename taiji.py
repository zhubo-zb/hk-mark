# -*- coding: utf-8 -*-
import json
import numpy as np
from scipy.stats import chi2 as C

ao = sorted(json.load(open("ao_all.json")), key=lambda r: (r["lotteryDate"], int(r["period"])))
te = [int(r["ns"]) for r in ao]
dt = [r["lotteryDate"] for r in ao]
yr = [int(r["year"]) for r in ao]
N = len(te)
ST = 201

ODD = [v for v in range(1, 50) if v % 2 == 1]
EVEN = [v for v in range(1, 50) if v % 2 == 0]
R = {}


def bt(pool_fn, name):
    hit = 0
    tot = 0
    sizes = []
    seq = []
    for t in range(ST, N):
        pool = pool_fn(t)
        if not pool:
            seq.append(None)
            continue
        tot += 1
        ok = te[t] in pool
        hit += ok
        sizes.append(len(pool))
        seq.append(1 if ok else 0)
    if tot == 0:
        return dict(name=name, n=0, hit=0, rate=0, size=0, per=0, max_miss=0, seq=[])
    s2 = [x for x in seq if x is not None]
    mx = cur = 0
    for x in s2:
        cur = 0 if x else cur + 1
        mx = max(mx, cur)
    avg = float(np.mean(sizes))
    rate = hit / tot
    return dict(name=name, n=tot, hit=hit, rate=round(rate * 100, 2),
                size=round(avg, 1), per=round((rate * 46.0 / avg - 1.0) * 100, 2),
                max_miss=mx, seq=s2)


def Sm(t, k):
    s = 0
    for i in range(max(0, t - k), t):
        s += 1 if te[i] % 2 == 1 else -1
    return s


R["curve"] = [Sm(t, 13) for t in range(N)]

for k in (3, 5, 8, 13, 21):
    R["t1_%d" % k] = bt(lambda t, k=k: (EVEN if Sm(t, k) > 0 else ODD), "阴阳反转 k=%d" % k)
for k in (5, 13):
    R["t1r_%d" % k] = bt(lambda t, k=k: (ODD if Sm(t, k) > 0 else EVEN), "阴阳倒置 k=%d" % k)

for k, th in ((13, 7), (13, 5), (5, 5)):
    R["t2_%d_%d" % (k, th)] = bt(
        lambda t, k=k, th=th: (EVEN if Sm(t, k) >= th else (ODD if Sm(t, k) <= -th else None)),
        "太极眼 k=%d |S|>=%d" % (k, th))


def si(v):
    big = v >= 25
    od = v % 2 == 1
    if big and od:
        return 0
    if big and not od:
        return 1
    if (not big) and not od:
        return 2
    return 3


POOL4 = {0: [v for v in range(25, 50) if v % 2 == 1],
         1: [v for v in range(25, 50) if v % 2 == 0],
         2: [v for v in range(1, 25) if v % 2 == 0],
         3: [v for v in range(1, 25) if v % 2 == 1]}

M4 = np.zeros((4, 4))
for i in range(1, N):
    M4[si(te[i - 1]), si(te[i])] += 1
rs = M4.sum(1, keepdims=True)
cs = M4.sum(0, keepdims=True)
e4 = rs @ cs / M4.sum()
q4 = float(((M4 - e4) ** 2 / np.where(e4 == 0, 1, e4)).sum())
R["sixiang"] = dict(matrix=[[int(x) for x in r] for r in M4], chi2=round(q4, 2), df=9,
                    p=round(float(1 - C.cdf(q4, 9)), 4),
                    sizes=[len(POOL4[i]) for i in range(4)])

R["t3_best"] = bt(lambda t: POOL4[int(np.argmax(M4[si(te[t - 1])]))], "四象转移最优")
R["t3_clock"] = bt(lambda t: POOL4[(si(te[t - 1]) + 1) % 4], "四象顺时针")
R["t3_stay"] = bt(lambda t: POOL4[si(te[t - 1])], "四象原地")


def t4(rad):
    def f(t):
        c = 50 - te[t - 1]
        return [v for v in range(1, 50) if min(abs(v - c), 50 - abs(v - c)) <= rad]
    return f


R["t4_r2"] = bt(t4(2), "对极 +-2")
R["t4_r4"] = bt(t4(4), "对极 +-4")

G8 = {}
for v in range(1, 50):
    G8.setdefault(v % 8, []).append(v)
M8 = np.zeros((8, 8))
for i in range(1, N):
    M8[te[i - 1] % 8, te[i] % 8] += 1
rs = M8.sum(1, keepdims=True)
cs = M8.sum(0, keepdims=True)
e8 = rs @ cs / M8.sum()
q8 = float(((M8 - e8) ** 2 / np.where(e8 == 0, 1, e8)).sum())
R["bagua"] = dict(chi2=round(q8, 2), df=49, p=round(float(1 - C.cdf(q8, 49)), 4),
                  sizes=[len(G8[k]) for k in range(8)], matrix=[[int(x) for x in r] for r in M8])

R["t5_best"] = bt(lambda t: G8[int(np.argmax(M8[te[t - 1] % 8]))], "八卦转移最优")
R["t5_clock"] = bt(lambda t: G8[(te[t - 1] + 1) % 8], "八卦进一位")

for tag, tl in (("9", {9}), ("39", {3, 9}), ("69", {6, 9}), ("3", {3}), ("6", {6}), ("0", {0})):
    R["tail_" + tag] = bt(lambda t, tl=tl: [v for v in range(1, 50) if v % 10 in tl], "尾 " + tag)

y9 = {}
for i in range(N):
    y9.setdefault(yr[i], [0, 0])
    y9[yr[i]][1] += 1
    if te[i] % 10 == 9:
        y9[yr[i]][0] += 1
R["tail9_year"] = {str(k): dict(hit=v[0], n=v[1], rate=round(v[0] / v[1] * 100, 2)) for k, v in sorted(y9.items())}

fq = {}
for v in te:
    fq[v % 10] = fq.get(v % 10, 0) + 1
R["tail_freq"] = {int(k): v for k, v in sorted(fq.items())}
R["odd_total"] = dict(odd=sum(1 for v in te if v % 2 == 1), even=sum(1 for v in te if v % 2 == 0))
R["now"] = dict(S13=Sm(N - 1, 13), S5=Sm(N - 1, 5), S3=Sm(N - 1, 3), S21=Sm(N - 1, 21),
                last=te[-1], last_date=dt[-1], period=333)

json.dump(R, open("taiji.json", "w"), ensure_ascii=False)
