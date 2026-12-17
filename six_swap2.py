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

# ===== 检验一：近3期出现过的肖，下期还出现吗 =====
inside = 0
outside = 0
codes_in = 0
codes_out = 0
for t in range(START, N):
    S3 = set(it[3] for it in seq[t - 3:t])
    cin = sum(CNT[z] for z in S3)
    cout = 49 - cin
    codes_in += cin
    codes_out += cout
    if seq[t][3] in S3:
        inside += 1
    else:
        outside += 1
tot = inside + outside
print("=== 近3期出现过的肖，下一期会不会再出 ===")
print("  落在「近3期出过的肖」里 : %d 次  %.2f%%" % (inside, inside * 100.0 / tot))
print("  落在「近3期没出过的肖」里: %d 次  %.2f%%" % (outside, outside * 100.0 / tot))
print("  这些肖的平均码数占比      : %.2f%%（纯随机该有的命中）" % (codes_in * 100.0 / (codes_in + codes_out)))
print("  超额 : %+.2f 个点" % (inside * 100.0 / tot - codes_in * 100.0 / (codes_in + codes_out)))

# ===== 检验二：近3期的肖，有几个落在六肖池里 =====
print()
print("=== 近3期出现的肖中，落在六肖池里的个数 ===")


def base(t, K=10):
    c = {z: 0 for z in ZOD}
    for it in seq[t - K:t]:
        c[it[3]] += 1
    rank = sorted(ZOD, key=lambda z: (c[z], ORDER[z]))
    pk = rank[:6]
    if "马" not in pk:
        pk = rank[:5] + ["马"]
    return pk, rank, c


cntk = Counter()
for t in range(START, N):
    pk, rank, c = base(t)
    S3 = set(it[3] for it in seq[t - 3:t])
    cntk[len(set(pk) & S3)] += 1
totk = sum(cntk.values())
for k in sorted(cntk):
    print("  %d 个 : %5d 次  %6.2f%%" % (k, cntk[k], cntk[k] * 100.0 / totk))
print("  平均 %.2f 个（想「剔两个」时经常凑不够）"
      % (sum(k * v for k, v in cntk.items()) / float(totk)))

# ===== 强制换满 2 个的版本 =====
print()
print("%-32s %-8s %-7s %-8s %-8s %s" % ("方案", "命中率", "均码", "每元", "平均重合", "每期换"))
print("-" * 80)


def variant(t, kind):
    pk, rank, c = base(t)
    S3 = set(it[3] for it in seq[t - 3:t])
    pool = list(pk)
    out = []
    if kind == "f1":   # 近3期优先剔，不足2个用池中10期最热的补（马除外）
        out = sorted([z for z in pool if z in S3], key=lambda z: (-c[z], ORDER[z]))[:2]
        if len(out) < 2:
            rest = sorted([z for z in pool if z not in out and z != "马"],
                          key=lambda z: (-c[z], ORDER[z]))
            out += rest[:2 - len(out)]
    elif kind == "f2":  # 近3期优先剔，不足用「冷序最后」补（池里最不冷的那几个）
        out = sorted([z for z in pool if z in S3], key=lambda z: (-c[z], ORDER[z]))[:2]
        if len(out) < 2:
            rest = sorted([z for z in pool if z not in out and z != "马"],
                          key=lambda z: (c[z], -ORDER[z]))
            out += rest[:2 - len(out)]
    elif kind == "f3":  # 不看近3期，直接剔池中10期最热2个（马除外）
        out = sorted([z for z in pool if z != "马"], key=lambda z: (-c[z], ORDER[z]))[:2]
    elif kind == "f4":  # 剔池中10期最冷2个（马除外）
        out = sorted([z for z in pool if z != "马"], key=lambda z: (c[z], ORDER[z]))[:2]
    add = [z for z in rank if z not in pool][:len(out)]
    return [z for z in pool if z not in out] + add


for kind, nm in [("f1", "换满2：近3期优先+最热补（马保护）"),
                 ("f2", "换满2：近3期优先+池尾补（马保护）"),
                 ("f3", "换满2：纯剔池中10期最热2"),
                 ("f4", "换满2：纯剔池中10期最冷2")]:
    hit = 0
    tot2 = 0
    csum = 0
    same = Counter()
    prev = None
    for t in range(START, N):
        pk = variant(t, kind)
        csum += sum(CNT[z] for z in pk)
        tot2 += 1
        if seq[t][3] in pk:
            hit += 1
        if prev is not None:
            same[len(set(pk) & set(prev))] += 1
        prev = pk
    rate = hit * 100.0 / tot2
    avgk = csum / float(tot2)
    st = sum(same.values())
    avg = sum(k * v for k, v in same.items()) / st
    print("%-32s %7.2f%% %6.2f %7.2f%% %7.2f %7.2f"
          % (nm, rate, avgk, rate * 46.0 / avgk - 100, avg, 6 - avg))

# 336 期
print()
print("=== 336 期 ===")
for kind in ("f1", "f2", "f3", "f4"):
    print("  %-8s %s" % (kind, " ".join(variant(N, kind))))
