# -*- coding: utf-8 -*-
import json, random, statistics as st
from collections import Counter

D = json.load(open("ao_all.json"))
D.sort(key=lambda r: (r["lotteryDate"], int(r["period"])))
ZOD = ["鼠", "牛", "虎", "兔", "龙", "蛇", "马", "羊", "猴", "鸡", "狗", "猪"]
ORDER = {z: i for i, z in enumerate(ZOD)}
CNT = {"马": 5, "鼠": 4, "牛": 4, "虎": 4, "兔": 4, "龙": 4, "蛇": 4, "羊": 4,
       "猴": 4, "鸡": 4, "狗": 4, "猪": 4}

m = {}
for r in D[-400:]:
    for x in r["numberList"]:
        m[int(x["number"])] = x["shengXiao"]
seq = [(r["lotteryDate"], int(r["period"]), int(r["numberList"][6]["number"]),
        r["numberList"][6]["shengXiao"]) for r in D]
for d, p, n in [("2026-11-30", 334, 24), ("2026-12-01", 335, 22)]:
    seq.append((d, p, n, m[n]))
N = len(seq)
START = 30


def base(t, K=10):
    c = {z: 0 for z in ZOD}
    for it in seq[t - K:t]:
        c[it[3]] += 1
    rank = sorted(ZOD, key=lambda z: (c[z], ORDER[z]))
    pk = rank[:6]
    if "马" not in pk:
        pk = rank[:5] + ["马"]
    return pk, rank, c


def make(t, kind, rnd=None):
    pk, rank, c = base(t)
    S3 = set(it[3] for it in seq[t - 3:t])
    pool = list(pk)
    out = []
    if kind == "f1":
        out = sorted([z for z in pool if z in S3], key=lambda z: (-c[z], ORDER[z]))[:2]
        if len(out) < 2:
            rest = sorted([z for z in pool if z not in out and z != "马"],
                          key=lambda z: (-c[z], ORDER[z]))
            out += rest[:2 - len(out)]
    elif kind == "f2":
        out = sorted([z for z in pool if z in S3], key=lambda z: (-c[z], ORDER[z]))[:2]
        if len(out) < 2:
            rest = sorted([z for z in pool if z not in out and z != "马"],
                          key=lambda z: (c[z], -ORDER[z]))
            out += rest[:2 - len(out)]
    elif kind == "f3":
        out = sorted([z for z in pool if z != "马"], key=lambda z: (-c[z], ORDER[z]))[:2]
    elif kind == "f4":
        out = sorted([z for z in pool if z != "马"], key=lambda z: (c[z], ORDER[z]))[:2]
    elif kind == "rand2":
        cand = [z for z in pool if z != "马"]
        out = rnd.sample(cand, min(2, len(cand)))
    elif kind == "base":
        return pool
    add = [z for z in rank if z not in pool][:len(out)]
    return [z for z in pool if z not in out] + add


def hits(picks):
    h = 0
    for t in range(START, N):
        if seq[t][3] in picks[t - START]:
            h += 1
    return h


TOT = N - START
print("回测期数", TOT)
print()

res = {}
for kind in ("base", "f1", "f2", "f3", "f4"):
    picks = [make(t, kind) for t in range(START, N)]
    h = hits(picks)
    res[kind] = (h, picks)
    print("%-6s 中 %4d / %d = %.2f%%" % (kind, h, TOT, h * 100.0 / TOT))

# 随机换2个的置换基准
random.seed(7)
rs = []
for trial in range(300):
    rnd = random.Random(1000 + trial)
    picks = [make(t, "rand2", rnd) for t in range(START, N)]
    rs.append(hits(picks) * 100.0 / TOT)
rs.sort()
print()
print("=== 每期随机换 2 个肖（300 次置换）===")
print("  中位 %.2f%%  均值 %.2f%%  5%%分位 %.2f%%  95%%分位 %.2f%%  最好 %.2f%%  最差 %.2f%%"
      % (rs[150], st.mean(rs), rs[15], rs[285], rs[-1], rs[0]))
for kind in ("f1", "f2", "f3", "f4"):
    h = res[kind][0]
    r = h * 100.0 / TOT
    better = sum(1 for x in rs if x >= r)
    print("  %s = %.2f%%  → 300 次随机里有 %d 次比它好（p=%.3f）" % (kind, r, better, better / 300.0))

# 分年
print()
print("=== 分年 ===")
years = sorted(set(seq[t][0][:4] for t in range(START, N)))
print("%-6s %s" % ("方案", "  ".join(years)))
for kind in ("base", "f1", "f2", "f3", "f4"):
    picks = res[kind][1]
    line = []
    for y in years:
        a = 0
        b = 0
        for t in range(START, N):
            if seq[t][0][:4] != y:
                continue
            b += 1
            if seq[t][3] in picks[t - START]:
                a += 1
        line.append("%5.1f%%" % (a * 100.0 / b))
    print("%-6s %s" % (kind, "  ".join(line)))

json.dump({"tot": TOT, "rand": {"med": rs[150], "mean": st.mean(rs), "p5": rs[15],
                                "p95": rs[285], "max": rs[-1], "min": rs[0]},
           "hit": {k: res[k][0] for k in res}},
          open("six_perm.json", "w"), ensure_ascii=False)
