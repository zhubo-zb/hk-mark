# -*- coding: utf-8 -*-
import json
from collections import Counter

D = json.load(open("ao_all.json"))
D.sort(key=lambda r: (r["lotteryDate"], int(r["period"])))
seen = set()
C = []
for r in D:
    k = (r["lotteryDate"], int(r["period"]))
    if k in seen:
        continue
    seen.add(k)
    C.append(r)
D = C
N = len(D)
ts = [int(r["numberList"][6]["number"]) for r in D]
START = 201
W = list(range(START, N))
M = len(W)


def hist_cnt(t):
    c = dict.fromkeys(range(1, 50), 0)
    for i in range(0, t):
        c[ts[i]] += 1
    return c


def gap_of(t):
    g = dict.fromkeys(range(1, 50), 0)
    last = {}
    for i in range(t - 1, -1, -1):
        v = ts[i]
        if v not in last:
            last[v] = t - 1 - i
    for n in range(1, 50):
        g[n] = last.get(n, t)
    return g


def recent(t, k):
    c = dict.fromkeys(range(1, 50), 0)
    for i in range(max(0, t - k), t):
        c[ts[i]] += 1
    return c


rules = ["dyn_cold", "dyn_coldgap", "hot3", "hot5", "hot10", "hot20", "lastdraw", "lasttail"]


def kill_one(t, rule):
    if rule == "dyn_cold":
        c = hist_cnt(t)
        return sorted(range(1, 50), key=lambda n: (c[n], n))[0]
    if rule == "dyn_coldgap":
        g = gap_of(t)
        return sorted(range(1, 50), key=lambda n: (-g[n], n))[0]
    if rule.startswith("hot"):
        k = int(rule[3:])
        c = recent(t, k)
        return sorted(range(1, 50), key=lambda n: (-c[n], n))[0]
    if rule == "lastdraw":
        return ts[t - 1]
    if rule == "lasttail":
        tl = ts[t - 1] % 10
        cand = [n for n in range(1, 50) if n % 10 == tl and n != ts[t - 1]]
        g = gap_of(t)
        if not cand:
            return ts[t - 1]
        return sorted(cand, key=lambda n: (g[n], n))[0]
    return 34


print("48 码方案：每期杀掉 1 码，测哪种杀法漏得最少")
print("杀法              漏中次数   命中期数   命中率     每元")
best = None
out = []
for r in rules:
    miss = 0
    for t in W:
        k = kill_one(t, r)
        if ts[t] == k:
            miss += 1
    got = M - miss
    ev = got / M * 46 / 48 * 100 - 100
    out.append(dict(rule=r, miss=miss, got=got, rate=round(got / M * 100, 2), ev=round(ev, 2)))
    print("%-16s %4d 次   %4d 期   %.2f%%   %+.2f%%" % (r, miss, got, got / M * 100, ev))
    if best is None or got > best[1]:
        best = (r, got)

print()
print("最优杀法：%s  命中 %d 期（目标 2200，%s）" % (best[0], best[1], "达标" if best[1] >= 2200 else "不够"))

# 最优杀法的逐期细节
r = best[0]
misses = [(D[t]["lotteryDate"], int(D[t]["period"]), ts[t]) for t in W if ts[t] == kill_one(t, r)]
print()
print("漏中的 %d 期（前 20 条）：" % len(misses))
for a, b, c in misses[:20]:
    print("  %s 第%s期 特%2d" % (a, b, c))

json.dump(out, open("kill1.json", "w"), ensure_ascii=False, indent=1)
