# -*- coding: utf-8 -*-
import json
from itertools import combinations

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

START = 201
cut = min(t for t in range(N) if dt[t] >= "2025-01-01")
SIZE = {0: 4}
for d in range(1, 10):
    SIZE[d] = 5


def codes(tl):
    s = set()
    for d in tl:
        for v in range(d, 50, 10):
            if v >= 1:
                s.add(v)
    return s


print("2025-01 起 %d 期（%s ~ %s）" % (N - cut, dt[cut], dt[N - 1]))
rows = []
for k in (2, 3):
    for tl in combinations(range(10), k):
        cs = codes(tl)
        sz = len(cs)
        ok = 0
        okr = 0
        nr = N - cut
        for t in range(START, N):
            h = 1 if ts[t] in cs else 0
            ok += h
            if t >= cut:
                okr += h
        n = N - START
        ev = ok / n * 46 / sz - 1
        evr = okr / nr * 46 / sz - 1
        rows.append(dict(tails="".join(map(str, tl)), size=sz,
                         rate=round(ok / n * 100, 2), ev=round(ev * 100, 2),
                         rrate=round(okr / nr * 100, 2), rev=round(evr * 100, 2)))

print()
print("最近段每元 > 0 的组合：")
pos = [r for r in rows if r["rev"] > 0]
pos.sort(key=lambda r: -r["rev"])
print("  共 %d / %d 组" % (len(pos), len(rows)))
for r in pos[:15]:
    print("   %-3s 码数%2d  最近命中%6.2f%%  最近每元%+6.2f%%   全样本%6.2f%% 每元%+6.2f%%" %
          (r["tails"], r["size"], r["rrate"], r["rev"], r["rate"], r["ev"]))

print()
print("两段都正的组合：")
both = [r for r in rows if r["rev"] > 0 and r["ev"] > 0]
both.sort(key=lambda r: -(r["rev"] + r["ev"]))
print("  共 %d 组" % len(both))
for r in both[:15]:
    print("   %-3s 码数%2d  最近%6.2f%%/%+6.2f%%   全样本%6.2f%%/%+6.2f%%" %
          (r["tails"], r["size"], r["rrate"], r["rev"], r["rate"], r["ev"]))

# 随机基线：最近段随机组合的每元分布
import random
random.seed(11)
base = []
for _ in range(400):
    k = random.choice([2, 3])
    tl = random.sample(range(10), k)
    cs = codes(tl)
    sz = len(cs)
    okr = sum(1 for t in range(cut, N) if ts[t] in cs)
    base.append(okr / (N - cut) * 46 / sz - 1)
base.sort()
print()
print("最近段随机组合每元：中位 %+.2f%%  最好 %+.2f%%  有%+.2f%%的组合跑赢中位" %
      (base[200] * 100, base[-1] * 100, sum(1 for x in base if x > 0) / 4.0))
json.dump(dict(rows=rows, pos=len(pos), both=len(both), total=len(rows),
               rand_med=round(base[200] * 100, 2), rand_best=round(base[-1] * 100, 2),
               rand_pos=sum(1 for x in base if x > 0)),
          open("recent.json", "w"), ensure_ascii=False, indent=1)
