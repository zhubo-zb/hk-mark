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
ps = [[int(x["number"]) for x in r["numberList"][:6]] for r in D]

POOL = [6, 16, 26, 36, 46, 9, 19, 29, 39, 49]
P069 = [6, 9, 10, 16, 19, 20, 26, 29, 30, 36, 39, 40, 46, 49]
P169 = [1, 6, 9, 11, 16, 19, 21, 26, 29, 31, 36, 39, 41, 46, 49]

START = 201
# 三段按时间切
cut1 = min(t for t in range(N) if dt[t] >= "2023-01-01")
cut2 = min(t for t in range(N) if dt[t] >= "2025-01-01")
SEG = [(START, cut1, "2020-03~2022-12"), (cut1, cut2, "2023-01~2024-12"), (cut2, N, "2025-01~2026-11")]


def recent_cnt(t, k):
    c = {n: 0 for n in range(1, 50)}
    for i in range(max(0, t - k), t):
        c[ts[i]] += 1
    return c


def sel_for(t, kind):
    if kind == "pool10":
        return POOL
    if kind == "069":
        return P069
    if kind == "169":
        return P169
    if kind == "hot10k2":
        c = recent_cnt(t, 10)
        s = sorted(POOL, key=lambda n: (-c[n], n))
        return sorted(set(POOL) - set(s[:2]))
    if kind == "hot10k2_069":
        c = recent_cnt(t, 10)
        s = sorted(P069, key=lambda n: (-c[n], n))
        return sorted(set(P069) - set(s[:2]))
    if kind == "cold10k2_069":
        c = recent_cnt(t, 10)
        s = sorted(P069, key=lambda n: (c[n], n))
        return sorted(set(P069) - set(s[:2]))
    return POOL


for kind in ["pool10", "069", "169", "hot10k2", "hot10k2_069", "cold10k2_069"]:
    print("=== %s ===" % kind)
    for a, b, lab in SEG:
        ok = 0
        n = 0
        for t in range(a, b):
            sel = sel_for(t, kind)
            n += 1
            ok += 1 if ts[t] in sel else 0
        size = len(sel_for(a + 5, kind))
        rate = ok / n
        ev = rate * 46 / size - 1
        print("  %s  码数%2d  期数%4d  命中%4d  命中率%6.2f%%  每元%+6.2f%%" %
              (lab, size, n, ok, rate * 100, ev * 100))
    print()
