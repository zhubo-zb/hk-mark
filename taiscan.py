# -*- coding: utf-8 -*-
import json
import itertools
import numpy as np
from scipy.stats import norm

ao = sorted(json.load(open("ao_all.json")), key=lambda r: (r["lotteryDate"], int(r["period"])))
te = [int(r["ns"]) for r in ao]
yr = [int(r["year"]) for r in ao]
N = len(te)
ST = 201
SPLIT = 1200
R = {}

# 每个尾的码表
TL = {}
for v in range(1, 50):
    TL.setdefault(v % 10, []).append(v)


def pool_of(tset):
    return [v for v in range(1, 50) if v % 10 in tset]


def stat(tset, lo=ST, hi=N):
    pool = set(pool_of(tset))
    hit = n = 0
    for t in range(lo, hi):
        n += 1
        if te[t] in pool:
            hit += 1
    if n == 0:
        return None
    sz = len(pool)
    return dict(n=n, hit=hit, rate=round(hit / n * 100, 2),
                per=round((hit / n * 46.0 / sz - 1) * 100, 2), size=sz)


# 十尾体检
tinfo = {}
for tl in range(10):
    a = stat({tl})
    b = stat({tl}, ST, SPLIT)
    c = stat({tl}, SPLIT, N)
    y = {}
    for i in range(N):
        y.setdefault(yr[i], [0, 0])
        y[yr[i]][1] += 1
        if te[i] % 10 == tl:
            y[yr[i]][0] += 1
    yr_rate = {str(k): round(v[0] / v[1] * 100, 2) for k, v in sorted(y.items())}
    # z 值
    p0 = a["size"] / 49.0
    se = np.sqrt(p0 * (1 - p0) / a["n"])
    z = (a["rate"] / 100 - p0) / se
    tinfo[tl] = dict(size=a["size"], rate=a["rate"], all=a["per"], a=b["per"], b=c["per"],
                     z=round(float(z), 2), years=yr_rate,
                     pool=TL[tl])
R["tails"] = tinfo

# 组合扫描
def scan(k):
    out = []
    for ts in itertools.combinations(range(10), k):
        sa = stat(set(ts))
        sb = stat(set(ts), ST, SPLIT)
        sc = stat(set(ts), SPLIT, N)
        out.append(dict(combo="".join(str(x) for x in ts), size=sa["size"],
                        all=sa["per"], a=sb["per"], b=sc["per"],
                        rate=sa["rate"],
                        min3=min(sa["per"], sb["per"], sc["per"])))
    out.sort(key=lambda d: -d["min3"])
    return out


R["c3"] = scan(3)
R["c4"] = scan(4)
R["c5"] = scan(5)

# 三段全正的个数
for k in (3, 4, 5):
    R["pos%d" % k] = sum(1 for d in R["c%d" % k] if d["a"] > 0 and d["b"] > 0 and d["all"] > 0)

# 各尾两两/三尾的平均相关性（同出频率）
json.dump(R, open("tailscan.json", "w"), ensure_ascii=False)
