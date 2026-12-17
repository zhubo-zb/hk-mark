# -*- coding: utf-8 -*-
"""修正版：本命肖按农历年切换、码数按年取（本命 5、其他 4）"""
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


def total():
    s = 0
    for y in YY:
        s += 49
    return s


print("=== 基准校正 ===")
tc = Counter(YY)
tot_ma = sum(codes("马", y) for y in YY)
print("  按农历年，马的平均码数 = %.3f（不是 5）" % (tot_ma / float(N)))
print("  马的理论出现率 = %.2f%%（原来按 5/49 算成 10.20%%）" % (tot_ma * 100.0 / (N * 49)))
occur = sum(1 for z in Z if z == "马")
print("  马实际出现 %d / %d = %.2f%%" % (occur, N, occur * 100.0 / N))

# ===== 马：近10期 k 次 =====
print()
print("=== 马：近 10 期出现 k 次 → 下期马出现率（基准按年加权 %.2f%%）===" % (tot_ma * 100.0 / (N * 49)))
print("  %-5s %-9s %-8s %-10s %-10s %s" % ("k", "期数", "命中", "实测", "期望", "差"))
bk = defaultdict(lambda: [0, 0, 0.0])
for t in range(START, N):
    k = sum(1 for i in range(t - 10, t) if Z[i] == "马")
    bk[k][1] += 1
    bk[k][2] += codes("马", YY[t]) / 49.0
    if Z[t] == "马":
        bk[k][0] += 1
for k in sorted(bk):
    a, b, e = bk[k]
    print("  %-5d %-9d %-8d %8.2f%% %9.2f%% %+6.2f"
          % (k, b, a, a * 100.0 / b, e * 100.0 / b, a * 100.0 / b - e * 100.0 / b))

a2 = sum(bk[k][0] for k in bk if k >= 2)
b2 = sum(bk[k][1] for k in bk if k >= 2)
e2 = sum(bk[k][2] for k in bk if k >= 2)
p0 = e2 / b2
zz = (a2 - b2 * p0) / math.sqrt(b2 * p0 * (1 - p0))
print("  >> k>=2：%d/%d = %.2f%%，期望 %.2f%%，差 %+.2f，z=%.2f，单尾 p=%.3f"
      % (a2, b2, a2 * 100.0 / b2, p0 * 100, a2 * 100.0 / b2 - p0 * 100, zz,
         0.5 * math.erfc(zz / math.sqrt(2))))

a1 = sum(bk[k][0] for k in bk if k <= 1)
b1 = sum(bk[k][1] for k in bk if k <= 1)
e1 = sum(bk[k][2] for k in bk if k <= 1)
print("  >> k<=1：%d/%d = %.2f%%，期望 %.2f%%，差 %+.2f"
      % (a1, b1, a1 * 100.0 / b1, e1 * 100.0 / b1, a1 * 100.0 / b1 - e1 * 100.0 / b1))

# ===== 全 12 肖 k 曲线（正确基准）=====
print()
print("=== 全 12 肖：近 10 期 k 次 → 下期命中率（每期每肖用自己当年基准）===")
print("  %-5s %-10s %-9s %-9s %-9s %s" % ("k", "观测数", "命中", "实测", "期望", "差"))
gall = defaultdict(lambda: [0, 0, 0.0])
for t in range(START, N):
    c = Counter(Z[t - 10:t])
    for z in ZOD:
        k = c.get(z, 0)
        gall[k][1] += 1
        gall[k][2] += codes(z, YY[t]) / 49.0
        if Z[t] == z:
            gall[k][0] += 1
for k in sorted(gall):
    a, b, e = gall[k]
    if b < 200:
        continue
    print("  %-5d %-10d %-9d %8.2f%% %8.2f%% %+6.2f"
          % (k, b, a, a * 100.0 / b, e * 100.0 / b, a * 100.0 / b - e * 100.0 / b))


# ===== 六肖修正回测 =====
def six(t, mode="base"):
    c = Counter(Z[t - 10:t])
    rank = sorted(ZOD, key=lambda x: (c.get(x, 0), IX[x]))
    b = BM[YY[t]]
    pk = rank[:6]
    if b not in pk:
        pk = rank[:5] + [b]
    pk = list(pk)
    if mode == "nobm":
        pk = [x for x in pk if x != b]
        pk.append([x for x in rank if x not in pk][0])
    return pk


print()
print("=== 六肖（修正码数后）===")
print("  %-14s %-9s %-8s %-9s %s" % ("方案", "命中率", "均码", "每元", "平衡线"))
for mode, nm in (("base", "含本命（现行）"), ("nobm", "剔本命")):
    hit = 0
    csum = 0.0
    for t in range(START, N):
        pk = six(t, mode)
        csum += sum(codes(x, YY[t]) for x in pk)
        if Z[t] in pk:
            hit += 1
    rate = hit * 100.0 / (N - START)
    avgk = csum / float(N - START)
    print("  %-14s %8.2f%% %7.2f %8.2f%% %7.2f%%"
          % (nm, rate, avgk, rate * 46.0 / avgk - 100, avgk * 100.0 / 46))

# 336
t = N
c = Counter(Z[t - 10:t])
rank = sorted(ZOD, key=lambda x: (c.get(x, 0), IX[x]))
b = BM[YY[t - 1]]
print()
print("=== 336 期（农历 %d 年，本命 %s）===" % (YY[t - 1], b))
print("  近10期计数：", " ".join("%s%d" % (z, c.get(z, 0)) for z in ZOD))
print("  马在近 10 期出现 %d 次" % c.get("马", 0))
print("  历史「马近10期正好2次」且马开出的期数占比见上表 k=2 行")
