# -*- coding: utf-8 -*-
import json
from collections import Counter

D = json.load(open("ao_all.json"))
# 按日期 + 期号排序（修正 3 处同日颠倒）
D.sort(key=lambda r: (r["lotteryDate"], int(r["period"])))
# 去重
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
print("清洗后 %d 期  %s ~ %s" % (N, D[0]["lotteryDate"], D[-1]["lotteryDate"]))

# 期号连续性
per = [int(r["period"]) for r in D]
bad = [(i, D[i - 1]["lotteryDate"], per[i - 1], D[i]["lotteryDate"], per[i])
       for i in range(1, N) if per[i] - per[i - 1] not in (0, 1)]
print("剩余期号跳变 %d 处（跨年重置属正常）" % len(bad))

print()
for tail in (6, 9):
    idx = [i for i in range(N) if ts[i] % 10 == tail]
    dif = [idx[k] - idx[k - 1] for k in range(1, len(idx))]
    m = len(dif)
    p = len(idx) / N
    h = Counter(dif)
    # 几何分布期望：P(差=d) = (1-p)^(d-1) * p
    tot = 0
    chi = 0
    df = 0
    print("=== 尾 %d：出现 %d 次，占比 %.2f%%，间隔样本 %d ===" % (tail, len(idx), p * 100, m))
    print("  间隔  实际次数  期望次数   偏差")
    for g in range(0, 20):
        ob = h[g + 1]
        ex = m * ((1 - p) ** g) * p
        if ex >= 5:
            chi += (ob - ex) ** 2 / ex
            df += 1
            flag = ""
            if abs(ob - ex) > 2.2 * (ex ** 0.5):
                flag = "  <<<"
            print("  %3d 期  %5d   %7.1f  %+6.1f%s" % (g, ob, ex, ob - ex, flag))
    print("  卡方 %.2f  df %d  临界(0.05) %.2f" % (chi, df, df + 1.645 * (2 * df) ** 0.5))
    print()
