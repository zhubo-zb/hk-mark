# -*- coding: utf-8 -*-
import json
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


def build(kind, K=10):
    """返回 picks[t] = set，用 t 之前的数据"""
    picks = [None] * N
    for t in range(START, N):
        hist = seq[:t]
        if kind == "cold":
            win = hist[-K:]
            c = {z: 0 for z in ZOD}
            for it in win:
                c[it[3]] += 1
            rank = sorted(ZOD, key=lambda z: (c[z], ORDER[z]))
        elif kind == "hot":
            win = hist[-K:]
            c = {z: 0 for z in ZOD}
            for it in win:
                c[it[3]] += 1
            rank = sorted(ZOD, key=lambda z: (-c[z], ORDER[z]))
        elif kind == "gap":
            last = {}
            for i, it in enumerate(hist):
                last[it[3]] = i
            rank = sorted(ZOD, key=lambda z: (-(t - 1 - last.get(z, -1)), ORDER[z]))
        elif kind == "wgt":
            c = {z: 0.0 for z in ZOD}
            win = hist[-K:]
            L = len(win)
            for i, it in enumerate(win):
                w = 1.0 + 2.0 * (i >= L - 3)   # 最近 3 期权重 3
                c[it[3]] += w
            rank = sorted(ZOD, key=lambda z: (c[z], ORDER[z]))
        else:
            raise ValueError
        pk = rank[:6]
        if "马" not in pk:
            pk = rank[:5] + ["马"]
        picks[t] = set(pk)
    return picks


def evaluate(picks):
    hit = 0
    tot = 0
    codecnt = Counter()
    for t in range(START, N):
        pk = picks[t]
        if pk is None:
            continue
        tot += 1
        k = sum(CNT[z] for z in pk)
        codecnt[k] += 1
        if seq[t][3] in pk:
            hit += 1
    rate = hit * 100.0 / tot
    avgk = sum(k * v for k, v in codecnt.items()) / tot
    return hit, tot, rate, avgk


def change_stats(picks):
    same = Counter()
    prev = None
    for t in range(START, N):
        pk = picks[t]
        if pk is None:
            continue
        if prev is not None:
            same[len(pk & prev)] += 1
        prev = pk
    tot = sum(same.values())
    avg = sum(k * v for k, v in same.items()) / tot
    lo = min([k for k in same if same[k] > 0])
    return avg, lo, same, tot


print("%-22s %-9s %-8s %-8s %-9s %s" % ("取法", "命中率", "均码数", "每元", "平均重合", "最小重合"))
print("-" * 78)
rows = []
cfgs = [("cold", 10, "冷序 频次 K=10（现行）"),
        ("cold", 5, "冷序 频次 K=5"),
        ("cold", 3, "冷序 频次 K=3"),
        ("hot", 10, "热序 频次 K=10"),
        ("hot", 5, "热序 频次 K=5"),
        ("gap", 0, "遗漏值排序（久未出优先）"),
        ("wgt", 10, "加权频次 K=10（近3期×3）")]
for kind, K, name in cfgs:
    p = build(kind, K)
    hit, tot, rate, avgk = evaluate(p)
    avg, lo, same, st = change_stats(p)
    ev = rate * 46.0 / avgk - 100
    print("%-22s %7.2f%% %8.2f %7.2f%% %8.2f %8d" % (name, rate, avgk, ev, avg, lo))
    rows.append(dict(name=name, rate=rate, avgk=avgk, ev=ev, avg=avg,
                     dist={k: same[k] for k in same}))

json.dump(rows, open("six_alt.json", "w"), ensure_ascii=False)
print()
print("25 码平衡线 = 25/46 = %.2f%%" % (25 * 100.0 / 46))

# 现行方案分年
p = build("cold", 10)
print()
print("=== 现行（冷序 K=10）分年 ===")
by = {}
for t in range(START, N):
    y = seq[t][0][:4]
    d = by.setdefault(y, [0, 0])
    d[1] += 1
    if seq[t][3] in p[t]:
        d[0] += 1
for y in sorted(by):
    a, b = by[y]
    print("  %s  %3d/%3d = %6.2f%%" % (y, a, b, a * 100.0 / b))
