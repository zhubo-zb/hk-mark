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
        n += 1
        h += te[t] in pool_of(ts)
        sz.append(len(pool_of(ts)))
    a = float(np.mean(sz))
    return dict(n=n, hit=h, rate=round(h / n * 100, 2), per=round((h / n * 46.0 / a - 1) * 100, 2), size=round(a, 1))


def alt(p, t0=ST):
    def f(t):
        return {6, 9, 0} if ((t - t0) // p) % 2 == 0 else {6, 9, 3}
    return f


R["periods"] = {}
for p in (1, 2, 3, 5, 7, 9, 10, 14, 21, 30, 45, 60, 90, 120, 180, 240, 365):
    a = ev(alt(p), ST, SPLIT)
    b = ev(alt(p), SPLIT, N)
    c = ev(alt(p))
    R["periods"][str(p)] = dict(all=c["per"], a=a["per"], b=b["per"],
                                min3=min(a["per"], b["per"], c["per"]), size=c["size"])

# alt7 八段 + 逐年
ed = np.linspace(ST, N, 9).astype(int)
R["alt7_e8"] = [ev(alt(7), ed[i], ed[i + 1])["per"] for i in range(8)]

d = {}
for y in sorted(set(yr)):
    idx = [i for i in range(N) if yr[i] == y]
    h = sum(1 for i in idx if te[i] in pool_of(alt(7)(i)))
    d[str(y)] = round((h / len(idx) * 46.0 / 14.5 - 1) * 100, 1)
R["alt7_year"] = d

# 相位敏感性：alt7 换个起点
R["phase"] = {}
for off in range(7):
    v = ev(alt(7, ST + off))
    R["phase"][str(off)] = v["per"]

# 固定参照的八段
for nm, ts in (("f69", {6, 9}), ("f069", {0, 6, 9}), ("f369", {3, 6, 9})):
    R[nm + "_e8"] = [ev(lambda t, ts=ts: ts, ed[i], ed[i + 1])["per"] for i in range(8)]

json.dump(R, open("dyn3.json", "w"), ensure_ascii=False)
