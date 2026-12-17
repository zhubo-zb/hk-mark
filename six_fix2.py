# -*- coding: utf-8 -*-
"""修正后：分年、本命肖是否真偏热、换肖方案重算"""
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


# ===== 一、本命肖到底有没有偏多出 =====
print("=== 各农历年：本命肖实际出现率 vs 5/49 = 10.20% ===")
print("  %-6s %-5s %-7s %-8s %-9s %s" % ("年", "本命", "期数", "本命出", "实测", "差"))
tot_a = tot_b = 0
for y in sorted(set(YY)):
    idx = [i for i in range(N) if YY[i] == y]
    if len(idx) < 50:
        continue
    b = BM[y]
    a = sum(1 for i in idx if Z[i] == b)
    tot_a += a
    tot_b += len(idx)
    print("  %-6d %-5s %-7d %-8d %8.2f%%  %+5.2f"
          % (y, b, len(idx), a, a * 100.0 / len(idx), a * 100.0 / len(idx) - 10.20))
p0 = 5 / 49.0
zz = (tot_a - tot_b * p0) / math.sqrt(tot_b * p0 * (1 - p0))
print("  合计：%d/%d = %.2f%%，期望 10.20%%，z=%.2f，双尾 p=%.4f"
      % (tot_a, tot_b, tot_a * 100.0 / tot_b, zz, math.erfc(abs(zz) / math.sqrt(2))))

# ===== 二、六肖（含本命）分年 =====
print()
print("=== 六肖（含本命）分农历年 ===")
print("  %-6s %-7s %-9s %-9s %s" % ("年", "期数", "命中", "命中率", "均码"))
tot_h = tot_n = 0
cy = defaultdict(lambda: [0, 0, 0.0])
for t in range(START, N):
    c = Counter(Z[t - 10:t])
    rank = sorted(ZOD, key=lambda x: (c.get(x, 0), IX[x]))
    b = BM[YY[t]]
    pk = rank[:6]
    if b not in pk:
        pk = rank[:5] + [b]
    y = YY[t]
    cy[y][1] += 1
    cy[y][2] += sum(codes(x, y) for x in pk)
    if Z[t] in pk:
        cy[y][0] += 1
        tot_h += 1
    tot_n += 1
for y in sorted(cy):
    a, b_, k = cy[y]
    print("  %-6d %-7d %-9d %8.2f%% %7.2f" % (y, b_, a, a * 100.0 / b_, k / b_))
print("  合计 %d/%d = %.2f%%" % (tot_h, tot_n, tot_h * 100.0 / tot_n))

# ===== 三、换肖四方案重算（正确码数）=====
print()
print("=== 换肖方案（修正码数后）===")
print("  %-22s %-9s %-8s %-9s %s" % ("方案", "命中率", "均码", "每元", "平均重合"))


def pick(t, mode):
    c = Counter(Z[t - 10:t])
    rank = sorted(ZOD, key=lambda x: (c.get(x, 0), IX[x]))
    b = BM[YY[t]]
    pk = rank[:6]
    if b not in pk:
        pk = rank[:5] + [b]
    pool = list(pk)
    if mode == "base":
        return pool
    S3 = set(Z[t - 3:t])
    out = []
    if mode == "f1":
        out = sorted([z for z in pool if z in S3], key=lambda z: (-c.get(z, 0), IX[z]))[:2]
        if len(out) < 2:
            rest = sorted([z for z in pool if z not in out and z != b],
                          key=lambda z: (-c.get(z, 0), IX[z]))
            out += rest[:2 - len(out)]
    elif mode == "f2":
        out = sorted([z for z in pool if z in S3], key=lambda z: (-c.get(z, 0), IX[z]))[:2]
        if len(out) < 2:
            rest = sorted([z for z in pool if z not in out and z != b],
                          key=lambda z: (c.get(z, 0), -IX[z]))
            out += rest[:2 - len(out)]
    add = [z for z in rank if z not in pool][:len(out)]
    return [z for z in pool if z not in out] + add


for mode, nm in (("base", "基准（含本命）"), ("f1", "换2：近3期+最热补"),
                 ("f2", "换2：近3期+池尾补")):
    hit = 0
    csum = 0.0
    same = Counter()
    prev = None
    for t in range(START, N):
        pk = pick(t, mode)
        csum += sum(codes(x, YY[t]) for x in pk)
        if Z[t] in pk:
            hit += 1
        if prev is not None:
            same[len(set(pk) & set(prev))] += 1
        prev = pk
    rate = hit * 100.0 / tot_n
    avgk = csum / float(tot_n)
    st = sum(same.values())
    print("  %-22s %8.2f%% %7.2f %8.2f%% %7.2f"
          % (nm, rate, avgk, rate * 46.0 / avgk - 100,
             sum(k * v for k, v in same.items()) / float(st)))

# ===== 四、不剔本命但校验：本命冷热分组 =====
print()
print("=== 六肖按「本命近10期次数」分组的命中率 ===")
g = defaultdict(lambda: [0, 0])
for t in range(START, N):
    c = Counter(Z[t - 10:t])
    rank = sorted(ZOD, key=lambda x: (c.get(x, 0), IX[x]))
    b = BM[YY[t]]
    pk = rank[:6]
    if b not in pk:
        pk = rank[:5] + [b]
    k = 0 if c.get(b, 0) == 0 else (1 if c.get(b, 0) == 1 else 2)
    g[k][1] += 1
    if Z[t] in pk:
        g[k][0] += 1
for k in sorted(g):
    a, b_ = g[k]
    lab = {0: "本命 0 次", 1: "本命 1 次", 2: "本命 ≥2 次"}[k]
    print("  %-12s %5d 期  %6.2f%%" % (lab, b_, a * 100.0 / b_))
