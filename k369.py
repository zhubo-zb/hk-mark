# -*- coding: utf-8 -*-
import json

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

P369 = [3, 6, 9, 13, 16, 19, 23, 26, 29, 33, 36, 39, 43, 46, 49]
START = 201
cut = min(t for t in range(N) if dt[t] >= "2025-01-01")


def recent(t, k):
    c = dict.fromkeys(range(1, 50), 0)
    for i in range(max(0, t - k), t):
        c[ts[i]] += 1
    return c


print("369池(15码) 杀近K期最热N码 —— 稳定性扫描")
print(" K   杀1码(14)      杀2码(13)      杀3码(12)")
print("     全期 / 最近     全期 / 最近     全期 / 最近")
for K in (5, 8, 10, 12, 15, 20, 25, 30, 40):
    line = "%3d " % K
    for kill in (1, 2, 3):
        sz = 15 - kill
        ok = okr = 0
        for t in range(START, N):
            c = recent(t, K)
            s = sorted(P369, key=lambda n: (-c[n], n))
            sel = set(P369) - set(s[:kill])
            h = 1 if ts[t] in sel else 0
            ok += h
            if t >= cut:
                okr += h
        n = N - START
        nr = N - cut
        e1 = ok / n * 46 / sz * 100 - 100
        e2 = okr / nr * 46 / sz * 100 - 100
        line += "  %+6.2f / %+6.2f " % (e1, e2)
    print(line)

# 369 杀2(K=10) 按年份
print()
print("369 杀近10期最热2码 → 13码  按年份：")
from collections import OrderedDict
yr = OrderedDict()
for t in range(START, N):
    c = recent(t, 10)
    s = sorted(P369, key=lambda n: (-c[n], n))
    sel = set(P369) - set(s[:2])
    y = dt[t][:4]
    a, b = yr.get(y, (0, 0))
    yr[y] = (a + (1 if ts[t] in sel else 0), b + 1)
for y, (a, b) in yr.items():
    print("  %s  %3d/%3d  %5.2f%%  每元%+6.2f%%" % (y, a, b, a / b * 100, a / b * 46 / 13 * 100 - 100))
