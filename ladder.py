# -*- coding: utf-8 -*-
import json
from itertools import combinations

D = json.load(open("ao_all.json"))[::-1]
N = len(D)
ts = [int(r["numberList"][6]["number"]) for r in D]
per = [int(r["period"]) for r in D]

TAILS = {
    0: [10, 20, 30, 40],
    1: [1, 11, 21, 31, 41],
    2: [2, 12, 22, 32, 42],
    3: [3, 13, 23, 33, 43],
    4: [4, 14, 24, 34, 44],
    5: [5, 15, 25, 35, 45],
    6: [6, 16, 26, 36, 46],
    7: [7, 17, 27, 37, 47],
    8: [8, 18, 28, 38, 48],
    9: [9, 19, 29, 39, 49],
}

START, CUT = 201, 1200
W = list(range(START, N))
NW = len(W)


def ev(combo):
    ss = set()
    for c in combo:
        ss |= set(TAILS[c])
    size = len(ss)
    hit = sum(1 for t in W if ts[t] in ss)
    rate = hit / NW
    fa = [t for t in W if t < CUT]
    fb = [t for t in W if t >= CUT]
    a = sum(1 for t in fa if ts[t] in ss) / len(fa)
    b = sum(1 for t in fb if ts[t] in ss) / len(fb)
    ea = rate * 46 / size - 1
    e1 = a * 46 / size - 1
    e2 = b * 46 / size - 1
    return dict(combo="".join(str(c) for c in sorted(combo)), size=size, hit=hit,
                rate=rate, all=ea, a=e1, b=e2, min3=min(e1, e2, ea))


out = {}
for n in range(2, 8):
    best = None
    rows = []
    for combo in combinations(range(10), n):
        if 6 not in combo or 9 not in combo:
            continue
        r = ev(combo)
        rows.append(r)
        if best is None or r["min3"] > best["min3"]:
            best = r
    rows.sort(key=lambda x: -x["all"])
    out[n] = dict(best=best, top=rows[:3], cnt=len(rows))

json.dump(out, open("ladder.json", "w"), ensure_ascii=False, indent=1)
for n in range(2, 8):
    b = out[n]["best"]
    print("押%d尾 %-8s %3d码 命中%6.2f%% 全%+6.2f 前%+6.2f 后%+6.2f min3%+6.2f" %
          (n, b["combo"], b["size"], b["rate"] * 100, b["all"] * 100, b["a"] * 100, b["b"] * 100, b["min3"] * 100))
