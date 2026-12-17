# -*- coding: utf-8 -*-
import json
import numpy as np

ao = sorted(json.load(open("ao_all.json")), key=lambda r: (r["lotteryDate"], int(r["period"])))
te = [int(r["ns"]) for r in ao]
yr = [int(r["year"]) for r in ao]
N = len(te)
ST = 201
SPLIT = 1200
R = {}

def pool_of(ts):
    return set(v for v in range(1, 50) if v % 10 in ts)


def ev(fn, lo=ST, hi=N):
    h = n = 0
    sz = []
    for t in range(lo, hi):
        ts = fn(t)
        if not ts:
            continue
        n += 1
        h += te[t] in pool_of(ts)
        sz.append(len(ts) and len(pool_of(ts)))
    if n == 0:
        return None
    a = float(np.mean(sz))
    return dict(n=n, hit=h, rate=round(h / n * 100, 2), per=round((h / n * 46.0 / a - 1) * 100, 2), size=round(a, 1))


# 069 / 369 交替（只换第三尾）
def alt(p):
    def f(t):
        return {6, 9, 0} if ((t - ST) // p) % 2 == 0 else {6, 9, 3}
    return f
R["alt7"] = ev(alt(7))
R["alt20"] = ev(alt(20))
R["alt50"] = ev(alt(50))

# 69 + 上期尾
def last_tail(t):
    return {6, 9, te[t - 1] % 10}
R["bt_last"] = ev(last_tail)
R["bt_last_a"] = ev(last_tail, ST, SPLIT)
R["bt_last_b"] = ev(last_tail, SPLIT, N)

# 69 固定 逐年
def fixed69(t):
    return {6, 9}
def fixed069(t):
    return {0, 6, 9}

for nm, fn in (("f69", fixed69), ("f069", fixed069), ("blast", last_tail)):
    d = {}
    for y in sorted(set(yr)):
        idx = [i for i in range(N) if yr[i] == y]
        h = sum(1 for i in idx if te[i] in pool_of(fn(i)))
        sz = len(pool_of(fn(idx[0])))
        d[str(y)] = dict(rate=round(h / len(idx) * 100, 2),
                         per=round((h / len(idx) * 46.0 / sz - 1) * 100, 2))
    R["y_" + nm] = d

# 连错
def seq_stats(fn):
    seq = [1 if te[t] in pool_of(fn(t)) else 0 for t in range(ST, N)]
    mx = cur = 0
    for x in seq:
        cur = 0 if x else cur + 1
        mx = max(mx, cur)
    gaps, last = [], None
    for i, x in enumerate(seq):
        if x:
            if last is not None:
                gaps.append(i - last)
            last = i
    return dict(max_miss=mx, avg_gap=round(float(np.mean(gaps)), 2) if gaps else None,
                med=round(float(np.median(gaps)), 1) if gaps else None)

R["seq_f69"] = seq_stats(fixed69)
R["seq_f069"] = seq_stats(fixed069)
R["seq_blast"] = seq_stats(last_tail)

# 当前 log
R["now"] = dict(last=te[-1], lasttail=te[-1] % 10, period=333, date=ao[-1]["lotteryDate"])

json.dump(R, open("dyn2.json", "w"), ensure_ascii=False)
