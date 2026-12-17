# -*- coding: utf-8 -*-
"""单独检验：马近 10 期出得多了，下一期会不会回冷"""
import json, math
from collections import Counter, defaultdict

D = json.load(open("ao_all.json"))
D.sort(key=lambda r: (r["lotteryDate"], int(r["period"])))
ZOD = ["鼠", "牛", "虎", "兔", "龙", "蛇", "马", "羊", "猴", "鸡", "狗", "猪"]
IX = {z: i for i, z in enumerate(ZOD)}
BASE = 5.0 / 49

m = {}
for r in D[-400:]:
    for x in r["numberList"]:
        m[int(x["number"])] = x["shengXiao"]
seq = [(r["lotteryDate"], int(r["period"]), int(r["numberList"][6]["number"]),
        r["numberList"][6]["shengXiao"]) for r in D]
for d, p, n in [("2026-11-30", 334, 24), ("2026-12-01", 335, 22)]:
    seq.append((d, p, n, m[n]))
Z = [it[3] for it in seq]
N = len(Z)
START = 30


def norm_sf(x):
    return 0.5 * math.erfc(x / math.sqrt(2))


for K in (5, 10, 20):
    print("=== 马：近 %d 期出现 k 次 → 下一期马出现率（基准 %.2f%%）===" % (K, BASE * 100))
    print("  %-5s %-9s %-8s %-10s %s" % ("k", "期数", "命中", "命中率", "对基准"))
    bk = defaultdict(lambda: [0, 0])
    for t in range(max(START, K), N):
        k = sum(1 for i in range(t - K, t) if Z[i] == "马")
        bk[k][1] += 1
        if Z[t] == "马":
            bk[k][0] += 1
    for k in sorted(bk):
        a, b = bk[k]
        r = a * 100.0 / b
        print("  %-5d %-9d %-8d %7.2f%%  %+6.2f" % (k, b, a, r, r - BASE * 100))
    a2 = sum(bk[k][0] for k in bk if k >= 2)
    b2 = sum(bk[k][1] for k in bk if k >= 2)
    if b2:
        z = (a2 - b2 * BASE) / math.sqrt(b2 * BASE * (1 - BASE))
        print("  >> k>=2 合并：%d/%d = %.2f%%（期望 %.2f%%），z=%.2f，单尾 p=%.3f"
              % (a2, b2, a2 * 100.0 / b2, b2 * BASE * 100, z, norm_sf(z)))
    print()

# 全 12 肖的 k 曲线（每肖独立算后合并，限 n>=200 的桶）
print("=== 全 12 肖合并：近 10 期 k 次 → 下期命中率（每肖用自己基准）===")
print("  %-5s %-10s %-9s %-9s %-9s %s" % ("k", "观测数", "命中", "命中率", "期望", "差"))
gall = defaultdict(lambda: [0, 0, 0.0])
for t in range(max(START, 10), N):
    c = Counter(Z[t - 10:t])
    for z in ZOD:
        k = c.get(z, 0)
        bz = BASE if z == "马" else 4.0 / 49
        gall[k][1] += 1
        gall[k][2] += bz
        if Z[t] == z:
            gall[k][0] += 1
for k in sorted(gall):
    a, b, bs = gall[k]
    if b < 200:
        continue
    print("  %-5d %-10d %-9d %7.2f%% %8.2f%% %+6.2f"
          % (k, b, a, a * 100.0 / b, bs * 100.0 / b, a * 100.0 / b - bs * 100.0 / b))

# 条件剔马 vs 不剔
print()
print("=== 按条件剔马，整体成绩 ===")

def run(mode):
    hit = 0
    tot = 0
    csum = 0
    kcnt = Counter()
    for t in range(START, N):
        c = Counter(Z[t - 10:t])
        rank = sorted(ZOD, key=lambda x: (c.get(x, 0), IX[x]))
        pk = rank[:6]
        if "马" not in pk:
            pk = rank[:5] + ["马"]
        pk = list(pk)
        k = c.get("马", 0)
        if mode == "cond" and k >= 2:
            pk = [x for x in pk if x != "马"]
            add = [x for x in rank if x not in pk][0]
            pk.append(add)
            kcnt[1] += 1
        if mode == "always":
            pk = [x for x in pk if x != "马"]
            add = [x for x in rank if x not in pk][0]
            pk.append(add)
        csum += sum(5 if x == "马" else 4 for x in pk)
        tot += 1
        if Z[t] in pk:
            hit += 1
    rate = hit * 100.0 / tot
    avgk = csum / float(tot)
    print("  %-10s 命中 %4d/%d = %.2f%%  均码 %.2f  每元 %+.2f%%  剔马期数 %d"
          % (mode, hit, tot, rate, avgk, rate * 46.0 / avgk - 100, kcnt[1]))


for mode in ("never", "cond", "always"):
    run(mode)

# 336 期：马在 331、332 出现，10 期窗口内 2 次
print()
print("=== 336 期对应情形 ===")
c = Counter(Z[N - 10:N])
print("  近 10 期（326–335）马出现 %d 次" % c.get("马", 0))
print("  历史上「马近 10 期正好 2 次」的期数：%d" % sum(
    1 for t in range(max(START, 10), N) if sum(1 for i in range(t - 10, t) if Z[i] == "马") == 2))
a = sum(1 for t in range(max(START, 10), N)
        if sum(1 for i in range(t - 10, t) if Z[i] == "马") == 2 and Z[t] == "马")
b = sum(1 for t in range(max(START, 10), N)
        if sum(1 for i in range(t - 10, t) if Z[i] == "马") == 2)
print("  其中马开出 %d 期 = %.2f%%（基准 10.20%%）" % (a, a * 100.0 / b))
