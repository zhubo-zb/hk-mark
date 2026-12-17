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

P369 = [3, 6, 9, 13, 16, 19, 23, 26, 29, 33, 36, 39, 43, 46, 49]
START = 201
cut = min(t for t in range(N) if dt[t] >= "2025-01-01")
K, KILL = 15, 3


def recent(t, k):
    c = dict.fromkeys(range(1, 50), 0)
    for i in range(max(0, t - k), t):
        c[ts[i]] += 1
    return c


def sel(t):
    c = recent(t, K)
    s = sorted(P369, key=lambda n: (-c[n], n))
    return sorted(set(P369) - set(s[:KILL]))


yr = OrderedDict()
for t in range(START, N):
    y = dt[t][:4]
    a, b = yr.get(y, (0, 0))
    yr[y] = (a + (1 if ts[t] in sel(t) else 0), b + 1)

print("369池 杀近15期最热3码 → 12码  按年份：")
print("年份  中/总      命中率   每元")
for y, (a, b) in yr.items():
    print("  %s  %3d/%3d  %6.2f%%  %+6.2f%%" % (y, a, b, a / b * 100, a / b * 46 / 12 * 100 - 100))

tot = sum(a for a, b in yr.values())
totn = sum(b for a, b in yr.values())
print("  合计  %d/%d  %.2f%%  %+.2f%%" % (tot, totn, tot / totn * 100, tot / totn * 46 / 12 * 100 - 100))
r = [1 if ts[t] in sel(t) else 0 for t in range(cut, N)]
print("  最近段 %d/%d  %.2f%%  %+.2f%%" % (sum(r), len(r), sum(r) / len(r) * 100, sum(r) / len(r) * 46 / 12 * 100 - 100))

# 最近20期逐期
print()
print("最近 20 期逐期（12码）：")
for t in range(N - 20, N):
    s = sel(t)
    print("  %s 第%s期 特%2d(尾%d)  %s  %s" % (dt[t], per[t], ts[t], ts[t] % 10,
                                          "中" if ts[t] in s else "未中", " ".join("%02d" % x for x in s)))

# 334 期
c = recent(N, K)
s = sorted(P369, key=lambda n: (-c[n], n))
kill3 = s[:KILL]
next12 = sorted(set(P369) - set(kill3))
print()
print("334 期（下期）")
print("  近 %d 期特码频次（池内）：" % K, {n: c[n] for n in P369})
print("  剔除最热 3 码：", kill3)
print("  12 码：", " ".join("%02d" % x for x in next12))
json.dump(dict(year={y: [a, b] for y, (a, b) in yr.items()}, total=[tot, totn],
               recent=[sum(r), len(r)], next12=next12, kill3=kill3,
               freq={str(n): c[n] for n in P369}),
          open("final12.json", "w"), ensure_ascii=False)
