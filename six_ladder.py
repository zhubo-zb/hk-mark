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


def rank_at(t, K=10):
    c = {z: 0 for z in ZOD}
    for it in seq[t - K:t]:
        c[it[3]] += 1
    return sorted(ZOD, key=lambda z: (c[z], ORDER[z]))


print("%-6s %-6s %-9s %-9s %-9s %s" % ("肖数", "均码数", "实测命中", "随机期望", "平衡线", "每元"))
print("-" * 66)
rows = []
for nz in (2, 3, 4, 5, 6, 7):
    hit = 0
    tot = 0
    csum = 0
    for t in range(START, N):
        rk = rank_at(t)
        pk = rk[:nz]
        if "马" not in pk:
            pk = rk[:nz - 1] + ["马"]
        k = sum(CNT[z] for z in pk)
        csum += k
        tot += 1
        if seq[t][3] in pk:
            hit += 1
    rate = hit * 100.0 / tot
    avgk = csum / float(tot)
    exp = nz * 100.0 / 12
    bal = avgk * 100.0 / 46
    ev = rate * 46.0 / avgk - 100
    print("%-6d %7.2f %8.2f%% %8.2f%% %8.2f%% %6.2f%%"
          % (nz, avgk, rate, exp, bal, ev))
    rows.append(dict(nz=nz, avgk=avgk, rate=rate, exp=exp, bal=bal, ev=ev))

json.dump(rows, open("six_ladder.json", "w"), ensure_ascii=False)

# 每期换几个肖：三肖 / 四肖 / 五肖 的活性
print()
for nz in (3, 4, 5):
    same = Counter()
    prev = None
    for t in range(START, N):
        rk = rank_at(t)
        pk = rk[:nz]
        if "马" not in pk:
            pk = rk[:nz - 1] + ["马"]
        pk = set(pk)
        if prev is not None:
            same[len(pk & prev)] += 1
        prev = pk
    tot = sum(same.values())
    avg = sum(k * v for k, v in same.items()) / tot
    print("%d 肖：平均重合 %.2f 个（每期换 %.2f 个），最小重合 %d"
          % (nz, avg, nz - avg, min([k for k in same if same[k] > 0])))
