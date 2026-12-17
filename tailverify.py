# -*- coding: utf-8 -*-
import json
import numpy as np

ao = sorted(json.load(open("ao_all.json")), key=lambda r: (r["lotteryDate"], int(r["period"])))
te = [int(r["ns"]) for r in ao]
yr = [int(r["year"]) for r in ao]
N = len(te)
ST = 201
R = {}

def per(pool, lo, hi):
    hit = n = 0
    for t in range(lo, hi):
        n += 1
        if te[t] in pool:
            hit += 1
    if n == 0:
        return None
    return dict(n=n, hit=hit, rate=round(hit / n * 100, 2),
                per=round((hit / n * 46.0 / len(pool) - 1) * 100, 2), size=len(pool),
                hitrate=hit / n)

P069 = [v for v in range(1, 50) if v % 10 in (0, 6, 9)]
P369 = [v for v in range(1, 50) if v % 10 in (3, 6, 9)]
P0169 = [v for v in range(1, 50) if v % 10 in (0, 1, 6, 9)]
P06 = [v for v in range(1, 50) if v % 10 in (0, 6)]
P09 = [v for v in range(1, 50) if v % 10 in (0, 9)]
P6 = [v for v in range(1, 50) if v % 10 == 6]

R["pools"] = dict(p069=P069, p369=P369, p0169=P0169, p06=P06, p09=P09, p6=P6)

# 8 段
segs = np.linspace(ST, N, 9).astype(int)
R["eights"] = {}
for nm, pool in (("069", P069), ("369", P369), ("0169", P0169), ("06", P06), ("09", P09), ("6", P6)):
    R["eights"][nm] = [per(pool, segs[i], segs[i + 1]) for i in range(8)]
R["seg_edges"] = [int(x) for x in segs]

# 逐年
R["yearly"] = {}
for nm, pool in (("069", P069), ("369", P369), ("0169", P0169), ("6", P6)):
    d = {}
    for y in sorted(set(yr)):
        idx = [i for i in range(N) if yr[i] == y]
        h = sum(1 for i in idx if te[i] in pool)
        d[str(y)] = dict(rate=round(h / len(idx) * 100, 2),
                         per=round((h / len(idx) * 46.0 / len(pool) - 1) * 100, 2))
    R["yearly"][nm] = d

# 随机 14 码池的 min3 零分布
rng = np.random.default_rng(77)
allv = list(range(1, 50))
def min3_of(pool):
    p = per(pool, ST, 1200); q = per(pool, 1200, N); a = per(pool, ST, N)
    return min(p["per"], q["per"], a["per"])

obs = min3_of(P069)
sims = []
for _ in range(3000):
    pool = list(rng.choice(allv, size=14, replace=False))
    sims.append(min3_of(pool))
sims = np.array(sims)
R["null14"] = dict(obs=obs, mean=round(float(sims.mean()), 2), sd=round(float(sims.std()), 2),
                   q95=round(float(np.percentile(sims, 95)), 2),
                   q99=round(float(np.percentile(sims, 99)), 2),
                   p=round(float((np.sum(sims >= obs) + 1) / 3001), 4))

# 0714/其他 14 码组合的三段全正比例
R["null14_pos3"] = round(float(np.mean([1 if s > 0 else 0 for s in sims])), 4)

# 069 与 369 的差异：只在 5 个尾3 号 vs 4 个尾0 号
d3 = [3, 13, 23, 33, 43]
d0 = [10, 20, 30, 40]
def cnt(lo, hi, lst):
    return sum(1 for t in range(lo, hi) if te[t] in lst)
R["swap"] = dict(a3=cnt(ST, 1200, d3), a0=cnt(ST, 1200, d0),
                 b3=cnt(1200, N, d3), b0=cnt(1200, N, d0),
                 n3=len(d3), n0=len(d0))

# 069 的连错
def seq_stats(pool):
    seq = [1 if te[t] in pool else 0 for t in range(ST, N)]
    mx = cur = 0
    for x in seq:
        cur = 0 if x else cur + 1
        mx = max(mx, cur)
    # 平均间隔
    gaps = []
    last = None
    for i, x in enumerate(seq):
        if x:
            if last is not None:
                gaps.append(i - last)
            last = i
    return dict(max_miss=mx, avg_gap=round(float(np.mean(gaps)), 2) if gaps else None,
                med_gap=round(float(np.median(gaps)), 1) if gaps else None)
R["seq"] = {nm: seq_stats(p) for nm, p in (("069", P069), ("369", P369), ("0169", P0169), ("6", P6))}

json.dump(R, open("tailverify.json", "w"), ensure_ascii=False)
