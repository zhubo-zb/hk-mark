# -*- coding: utf-8 -*-
import json
import numpy as np

ao = sorted(json.load(open("ao_all.json")), key=lambda r: (r["lotteryDate"], int(r["period"])))
te = [int(r["ns"]) for r in ao]
yr = [int(r["year"]) for r in ao]
N = len(te)
ST = 201
R = {}

# 每尾逐年
for tl in range(10):
    d = {}
    for i in range(N):
        d.setdefault(yr[i], [0, 0])
        d[yr[i]][1] += 1
        if te[i] % 10 == tl:
            d[yr[i]][0] += 1
    R["y%d" % tl] = {str(k): round(v[0] / v[1] * 100, 2) for k, v in sorted(d.items())}

# 尾组合：全样本 / 前半 / 后半
SPLIT = 1200
def seg_pool(tl, lo, hi):
    hit = n = 0
    for t in range(max(ST, lo), min(N, hi)):
        n += 1
        if te[t] % 10 in tl:
            hit += 1
    sz = len([v for v in range(1, 50) if v % 10 in tl])
    return dict(n=n, hit=hit, rate=round(hit / n * 100, 2),
                per=round((hit / n * 46.0 / sz - 1) * 100, 2), size=sz)


for tag, tl in (("9", {9}), ("6", {6}), ("3", {3}), ("0", {0}), ("69", {6, 9}), ("39", {3, 9}),
                ("36", {3, 6}), ("369", {3, 6, 9}), ("60", {6, 0})):
    R["seg_" + tag] = dict(all=seg_pool(tl, ST, N), a=seg_pool(tl, ST, SPLIT), b=seg_pool(tl, SPLIT, N))

# 每尾前半后半
R["tail_split"] = {}
for tl in range(10):
    R["tail_split"][str(tl)] = seg_pool({tl}, ST, N)

# 八卦样本外
G8 = {}
for v in range(1, 50):
    G8.setdefault(v % 8, []).append(v)


def bagua_bt(learn_end, test_start, test_end):
    M = np.zeros((8, 8))
    for i in range(1, learn_end):
        M[te[i - 1] % 8, te[i] % 8] += 1
    hit = n = 0
    sz = []
    for t in range(test_start, test_end):
        prev = te[t - 1] % 8
        row = M[prev]
        if row.sum() == 0:
            continue
        g = int(np.argmax(row))
        pool = G8[g]
        n += 1
        hit += te[t] in pool
        sz.append(len(pool))
    if n == 0:
        return dict(n=0, rate=0, per=0, size=0)
    a = float(np.mean(sz))
    return dict(n=n, hit=hit, rate=round(hit / n * 100, 2),
                per=round((hit / n * 46.0 / a - 1) * 100, 2), size=round(a, 1))


R["bagua_oos"] = dict(insample=bagua_bt(N, ST, N), oos=bagua_bt(SPLIT, SPLIT, N),
                      first=bagua_bt(700, ST, SPLIT))

# 太极眼样本外
def Sm(t, k):
    s = 0
    for i in range(max(0, t - k), t):
        s += 1 if te[i] % 2 == 1 else -1
    return s


def eye(lo, hi, k=13, th=5):
    hit = n = 0
    for t in range(lo, hi):
        s = Sm(t, k)
        if s >= th:
            pool = [v for v in range(1, 50) if v % 2 == 0]
        elif s <= -th:
            pool = [v for v in range(1, 50) if v % 2 == 1]
        else:
            continue
        n += 1
        hit += te[t] in pool
    return dict(n=n, hit=hit, rate=round(hit / n * 100, 2) if n else 0)

R["eye_oos"] = dict(a=eye(ST, SPLIT), b=eye(SPLIT, N), all=eye(ST, N))

json.dump(R, open("taiji2.json", "w"), ensure_ascii=False)
