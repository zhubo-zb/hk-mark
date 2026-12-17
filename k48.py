# -*- coding: utf-8 -*-
import json
from collections import OrderedDict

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
dt = [r["lotteryDate"] for r in D]
per = [int(r["period"]) for r in D]
START = 201
W = list(range(START, N))
M = len(W)


def recent(t, k):
    c = dict.fromkeys(range(1, 50), 0)
    for i in range(max(0, t - k), t):
        c[ts[i]] += 1
    return c


def kill(t, k):
    c = recent(t, k)
    return sorted(range(1, 50), key=lambda n: (-c[n], n))[0]


print("杀近 K 期最热 1 码 —— K 值扫描（48 码，目标漏 ≤ 47）")
print(" K    漏中   命中期数   命中率")
best = (None, -1)
for K in range(2, 16):
    miss = sum(1 for t in W if ts[t] == kill(t, K))
    got = M - miss
    mark = " <<<" if got > best[1] else ""
    if got > best[1]:
        best = (K, got)
    print("%2d  %4d 次   %4d 期   %.2f%%%s" % (K, miss, got, got / M * 100, mark))
print()
print("最优 K = %d，命中 %d 期" % best)

# hot5 分年
K = 5
yr = OrderedDict()
for t in W:
    y = dt[t][:4]
    a, b = yr.get(y, (0, 0))
    yr[y] = (a + (0 if ts[t] == kill(t, K) else 1), b + 1)
print()
print("K=5 分年：")
print("年份   中/总      命中率    漏")
for y, (a, b) in yr.items():
    print("  %s  %3d/%3d   %.2f%%   %2d 次" % (y, a, b, a / b * 100, b - a))
ta = sum(a for a, b in yr.values())
tb = sum(b for a, b in yr.values())
print("  合计  %d/%d  %.2f%%  %d 次" % (ta, tb, ta / tb * 100, tb - ta))

# 334 期
c = recent(N, K)
order = sorted(range(1, 50), key=lambda n: (-c[n], n))
k334 = order[0]
print()
print("第 334 期（12-01）：")
print("  近 5 期特码：", [ts[i] for i in range(N - 5, N)])
print("  频次最高的号：%d（出现 %d 次）" % (k334, c[k334]))
print("  杀掉 %02d，押其余 48 码" % k334)
pool = [n for n in range(1, 50) if n != k334]
print("  48 码：", " ".join("%02d" % n for n in pool))
json.dump(dict(k334=k334, pool=pool, year={y: [a, b] for y, (a, b) in yr.items()},
               total=[ta, tb], bestK=best[0], bestGot=best[1]),
          open("plan48.json", "w"), ensure_ascii=False)
