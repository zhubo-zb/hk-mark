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
print("回测窗口 %d 期  (%d ~ %d)" % (M, START, N - 1))

# 全历史每号出现次数（1..49）
cnt = Counter(ts)
rows = [(n, cnt.get(n, 0)) for n in range(1, 50)]
rows.sort(key=lambda x: x[1])
print()
print("49 个号出现次数（少→多）：")
for i, (n, c) in enumerate(rows):
    print("  %2d  %3d 次  %5.2f%%" % (n, c, c / N * 100), end="")
    if i % 4 == 3:
        print()
print()

# 只用窗口内？这里用全历史统计做选择，回测在窗口内
print()
print("每号在窗口内(M=%d)出现次数，少→多：" % M)
c2 = Counter(ts[t] for t in W)
rw = sorted(((n, c2.get(n, 0)) for n in range(1, 50)), key=lambda x: x[1])
for i, (n, c) in enumerate(rw[:8]):
    print("  第%d冷: %2d  窗口内%d次  杀它最多中 %d 期" % (i + 1, n, c, M - c))

print()
print("=== 固定杀最冷 N 码，最多能中多少期 ===")
cum = 0
for k in range(1, 6):
    cum += rw[k - 1][1]
    print("  押 %d 码（杀最冷 %d 码）  最多中 %d / %d = %.2f%%  每元 %+.2f%%" %
          (49 - k, k, M - cum, M, (M - cum) / M * 100,
           (M - cum) / M * 46 / (49 - k) * 100 - 100))

# 达标所需最少码
need = 2200
print()
print("目标 %d 期：" % need)
for k in range(0, 6):
    c = sum(rw[i][1] for i in range(k))
    got = M - c
    print("  杀 %d 码 → 押 %d 码 → 中 %d 期 (%s)" % (k, 49 - k, got, "达标" if got >= need else "不够"))
