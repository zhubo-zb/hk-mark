# -*- coding: utf-8 -*-
import json
import random
from collections import deque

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
ps = [[int(x["number"]) for x in r["numberList"][:6]] for r in D]

POOL = [6, 16, 26, 36, 46, 9, 19, 29, 39, 49]   # 6尾 + 9尾 共10码
START = 201


def recent_cnt(t, k):
    c = {n: 0 for n in range(1, 50)}
    for i in range(max(0, t - k), t):
        c[ts[i]] += 1
    return c


def pick(t, rule, kill=2):
    """返回本期押注码"""
    if rule == "all":
        return POOL
    c5 = recent_cnt(t, 5)
    c10 = recent_cnt(t, 10)
    c20 = recent_cnt(t, 20)
    last = set(ps[t - 1]) | {ts[t - 1]}
    if rule == "hot5":
        s = sorted(POOL, key=lambda n: (-c5[n], n))
    elif rule == "cold5":
        s = sorted(POOL, key=lambda n: (c5[n], n))
    elif rule == "hot10":
        s = sorted(POOL, key=lambda n: (-c10[n], n))
    elif rule == "cold10":
        s = sorted(POOL, key=lambda n: (c10[n], n))
    elif rule == "hot20":
        s = sorted(POOL, key=lambda n: (-c20[n], n))
    elif rule == "cold20":
        s = sorted(POOL, key=lambda n: (c20[n], n))
    elif rule == "lastout":
        s = sorted(POOL, key=lambda n: (0 if n in last else 1, n))
    elif rule == "lastin":
        s = sorted(POOL, key=lambda n: (1 if n in last else 0, n))
    elif rule == "big":
        s = sorted(POOL, key=lambda n: -n)
    elif rule == "small":
        s = sorted(POOL, key=lambda n: n)
    elif rule == "even":
        s = sorted(POOL, key=lambda n: (n % 2, n))
    elif rule == "odd":
        s = sorted(POOL, key=lambda n: (1 - n % 2, n))
    else:
        s = None
    if s is None:
        return POOL
    return sorted(set(POOL) - set(s[:kill]))


res = []
rules = ["all", "hot5", "cold5", "hot10", "cold10", "hot20", "cold20",
         "lastout", "lastin", "big", "small", "even", "odd"]
for rule in rules:
    for kill in ([0] if rule == "all" else [2, 3]):
        ok = 0
        n = 0
        a_ok = a_n = b_ok = b_n = 0
        for t in range(START, N):
            sel = pick(t, rule, kill)
            hit = 1 if ts[t] in sel else 0
            n += 1
            ok += hit
            if t < 1200:
                a_n += 1
                a_ok += hit
            else:
                b_n += 1
                b_ok += hit
        size = len(POOL) if rule == "all" else len(POOL) - kill
        rate = ok / n
        ev = rate * 46 / size - 1
        res.append(dict(rule=rule, kill=kill, size=size, n=n, ok=ok, rate=rate,
                        ev=ev, a=round(a_ok / a_n * 100, 2), b=round(b_ok / b_n * 100, 2),
                        ea=round(a_ok / a_n * 46 / size - 1, 2),
                        eb=round(b_ok / b_n * 46 / size - 1, 2)))

# 随机对照：每期从10码随机杀2
random.seed(7)
for kill in (2, 3):
    tot = [0, 0]
    evs = []
    for rep in range(200):
        ok = 0
        n = 0
        for t in range(START, N):
            sel = random.sample(POOL, len(POOL) - kill)
            ok += 1 if ts[t] in sel else 0
            n += 1
        evs.append(ok / n * 46 / (len(POOL) - kill) - 1)
    avg = sum(evs) / len(evs)
    best = max(evs)
    res.append(dict(rule="random%d" % kill, kill=kill, size=len(POOL) - kill, n=N - START,
                    ok=0, rate=0, ev=avg, a=0, b=0, ea=0, eb=0, best=best))

res.sort(key=lambda r: -r["ev"])
print("10码池(6尾+9尾) 每期杀码 —— 按每元排序")
print("规则        码数   命中率   每元     前半每元  后半每元  前半率  后半率")
for r in res:
    if r["rule"].startswith("random"):
        print("%-10s %2d   ------  每元 %+6.2f%%  (200次最好 %+.2f%%)" % (r["rule"], r["size"], r["ev"] * 100, r["best"] * 100))
    else:
        print("%-10s %2d  %6.2f%%  %+6.2f%%   %+6.2f%%   %+6.2f%%  %5.2f%%  %5.2f%%" %
              (r["rule"], r["size"], r["rate"] * 100, r["ev"] * 100, r["ea"], r["eb"], r["a"], r["b"]))
json.dump(res, open("pool10.json", "w"), ensure_ascii=False, indent=1)
