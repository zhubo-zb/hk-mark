# -*- coding: utf-8 -*-
import json
from collections import Counter

D = json.load(open("ao_all.json"))
D.sort(key=lambda r: (r["lotteryDate"], int(r["period"])))

ZOD = ["鼠", "牛", "虎", "兔", "龙", "蛇", "马", "羊", "猴", "鸡", "狗", "猪"]
ORDER = {z: i for i, z in enumerate(ZOD)}

# 号码→生肖（用数据自带字段建映射）
m = {}
for r in D[-400:]:
    for x in r["numberList"]:
        m[int(x["number"])] = x["shengXiao"]

seq = []
for r in D:
    seq.append((r["lotteryDate"], int(r["period"]),
                int(r["numberList"][6]["number"]), r["numberList"][6]["shengXiao"]))
for d, p, n in [("2026-11-30", 334, 24), ("2026-12-01", 335, 22)]:
    seq.append((d, p, n, m[n]))

print("总期数", len(seq))


def pick_at(t, K, zhenma=True):
    """预测第 t 期：用 t 之前 K 期"""
    win = seq[max(0, t - K):t]
    c = {z: 0 for z in ZOD}
    for it in win:
        c[it[3]] += 1
    rank = sorted(ZOD, key=lambda z: (c[z], ORDER[z]))
    pk = rank[:6]
    if zhenma and "马" not in pk:
        pk = rank[:5] + ["马"]
    return set(pk), c


for K in (3, 5, 10, 15, 20):
    same = Counter()
    prev = None
    run = 0
    maxrun = 0
    tot = 0
    for t in range(K, len(seq)):
        pk, _ = pick_at(t, K)
        if prev is not None:
            same[len(pk & prev)] += 1
            tot += 1
            if pk == prev:
                run += 1
                maxrun = max(maxrun, run)
            else:
                run = 0
        prev = pk
    avg = sum(k * v for k, v in same.items()) / tot
    print()
    print("=== 窗口 K=%d 期（相邻两期六肖重合个数）===" % K)
    for k in range(6, -1, -1):
        v = same[k]
        if v:
            print("  重合%d个 : %5d 次  %6.2f%%" % (k, v, v * 100.0 / tot))
    print("  平均重合 %.2f 个（即每期平均换 %.2f 个）" % (avg, 6 - avg))
    print("  连续完全不变的期数：最长 %d 期" % maxrun)

# 细节：335->336 的窗口差异
print()
print("=== 325→335 窗口一进一出明细 ===")
w1 = [it for it in seq[-11:-1]]   # 325..334
w2 = [it for it in seq[-10:]]     # 326..335
print("  335 版窗口：", w1[0][1], "~", w1[-1][1])
print("  336 版窗口：", w2[0][1], "~", w2[-1][1])
print("  移出：", w1[0][1], "期 特%02d %s" % (w1[0][2], w1[0][3]))
print("  移入：", w2[-1][1], "期 特%02d %s" % (w2[-1][2], w2[-1][3]))
c1, c2 = {}, {}
for it in w1:
    c1[it[3]] = c1.get(it[3], 0) + 1
for it in w2:
    c2[it[3]] = c2.get(it[3], 0) + 1
print("  计数变化：")
for z in ZOD:
    a, b = c1.get(z, 0), c2.get(z, 0)
    if a != b:
        print("    %s  %d → %d  %s" % (z, a, b, "*变*"))
print("  其余 10 个肖计数完全未变（325 期与 335 期只涉及龙、鸡两个肖）")
