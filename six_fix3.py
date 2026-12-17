# -*- coding: utf-8 -*-
"""k=2 偏冷是否稳定；剔掉 k=2 的肖能不能用"""
import json, math
from collections import Counter, defaultdict

D = json.load(open("ao_all.json"))
D.sort(key=lambda r: (r["lotteryDate"], int(r["period"])))
ZOD = ["鼠", "牛", "虎", "兔", "龙", "蛇", "马", "羊", "猴", "鸡", "狗", "猪"]
IX = {z: i for i, z in enumerate(ZOD)}
CNY = {2019: '2019-02-05', 2020: '2020-01-25', 2021: '2021-02-12', 2022: '2022-02-01',
       2023: '2023-01-22', 2024: '2024-02-10', 2025: '2025-01-29', 2026: '2026-02-17'}
BM = {2019: '猪', 2020: '鼠', 2021: '牛', 2022: '虎', 2023: '兔', 2024: '龙',
      2025: '蛇', 2026: '马'}


def zy(d):
    y = int(d[:4])
    c = CNY.get(y)
    return y - 1 if (c and d < c) else y


m = {}
for r in D[-400:]:
    for x in r["numberList"]:
        m[int(x["number"])] = x["shengXiao"]
seq = [(r["lotteryDate"], int(r["period"]), int(r["numberList"][6]["number"]),
        r["numberList"][6]["shengXiao"]) for r in D]
for d, p, n in [("2026-11-30", 334, 24), ("2026-12-01", 335, 22)]:
    seq.append((d, p, n, m[n]))
Z = [it[3] for it in seq]
YY = [zy(it[0]) for it in seq]
N = len(Z)
START = 30


def codes(z, y):
    return 5 if z == BM[y] else 4


# ===== 一、k=2 偏冷：按时间三段 =====
print("=== 近10期正好出现 2 次的肖，下期命中率（三段）===")
segs = [(START, START + 800), (START + 800, START + 1600), (START + 1600, N)]
for i, (a, b) in enumerate(segs):
    h = 0
    n = 0
    e = 0.0
    for t in range(a, b):
        c = Counter(Z[t - 10:t])
        for z in ZOD:
            if c.get(z, 0) == 2:
                n += 1
                e += codes(z, YY[t]) / 49.0
                if Z[t] == z:
                    h += 1
    print("  第%d段 (%s ~ %s): %5d/%5d = %.2f%%，期望 %.2f%%，差 %+.2f"
          % (i + 1, seq[a][0], seq[b - 1][0], h, n, h * 100.0 / n, e * 100.0 / n,
             h * 100.0 / n - e * 100.0 / n))

# 分年
print()
print("  分农历年：")
for y in sorted(set(YY)):
    h = 0
    n = 0
    e = 0.0
    for t in range(START, N):
        if YY[t] != y:
            continue
        c = Counter(Z[t - 10:t])
        for z in ZOD:
            if c.get(z, 0) == 2:
                n += 1
                e += codes(z, y) / 49.0
                if Z[t] == z:
                    h += 1
    if n < 100:
        continue
    print("    %d: %4d/%4d = %5.2f%%  期望 %5.2f%%  差 %+.2f"
          % (y, h, n, h * 100.0 / n, e * 100.0 / n, h * 100.0 / n - e * 100.0 / n))

# ===== 二、剔掉 k=2 的肖，成绩如何 =====
print()
print("=== 方案：从六肖池里剔掉 k=2（近10期正好2次）的肖 ===")
print("  %-28s %-8s %-7s %-8s %s" % ("方案", "命中率", "均码", "每元", "备注"))


def run(mode):
    hit = 0
    csum = 0.0
    removed = 0
    tot = 0
    for t in range(START, N):
        c = Counter(Z[t - 10:t])
        rank = sorted(ZOD, key=lambda x: (c.get(x, 0), IX[x]))
        b = BM[YY[t]]
        pk = rank[:6]
        if b not in pk:
            pk = rank[:5] + [b]
        pk = list(pk)
        if mode == "drop2":
            pk = [x for x in pk if c.get(x, 0) != 2]
            removed += 1
        elif mode == "drop2nobm":
            pk = [x for x in pk if c.get(x, 0) != 2 or x == b]
            removed += 1
        csum += sum(codes(x, YY[t]) for x in pk)
        tot += 1
        if Z[t] in pk:
            hit += 1
    return hit, tot, csum / float(tot), removed


for mode, nm in (("base", "基准（不剔）"), ("drop2", "剔 k=2（含本命）"),
                 ("drop2nobm", "剔 k=2（本命除外）")):
    h, t2, ak, rm = run(mode)
    r = h * 100.0 / t2
    print("  %-28s %7.2f%% %6.2f %7.2f%%  %d 期有剔除"
          % (nm, r, ak, r * 46.0 / ak - 100, rm))

# ===== 三、马 k=2 的情形单独看 =====
print()
print("=== 马：近10期正好 2 次 → 下期马出现率 ===")
h = n = 0
e = 0.0
for t in range(START, N):
    c = Counter(Z[t - 10:t])
    if c.get("马", 0) == 2:
        n += 1
        e += codes("马", YY[t]) / 49.0
        if Z[t] == "马":
            h += 1
print("  %d/%d = %.2f%%，期望 %.2f%%，差 %+.2f"
      % (h, n, h * 100.0 / n, e * 100.0 / n, h * 100.0 / n - e * 100.0 / n))

print()
print("=== 336 期现状核对 ===")
c = Counter(Z[N - 10:N])
print("  近10期：", " ".join("%s%d" % (z, c.get(z, 0)) for z in ZOD))
print("  六肖池中 k=2 的肖：", [z for z in ["虎", "兔", "龙", "鼠", "牛", "马"] if c.get(z, 0) == 2])
