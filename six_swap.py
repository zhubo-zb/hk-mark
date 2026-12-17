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


def base_and_cnt(t, K=10):
    c = {z: 0 for z in ZOD}
    for it in seq[t - K:t]:
        c[it[3]] += 1
    rank = sorted(ZOD, key=lambda z: (c[z], ORDER[z]))
    pk = rank[:6]
    if "马" not in pk:
        pk = rank[:5] + ["马"]
    return pk, rank, c


def variant(t, kind):
    pk, rank, c = base_and_cnt(t)
    S3 = set(it[3] for it in seq[max(0, t - 3):t])
    pool = list(pk)
    if kind == "base":
        return pool
    if kind == "v1":       # 剔：池中属于近3期且10期最热的2个；补：池外冷序前2
        cand = sorted([z for z in pool if z in S3], key=lambda z: (-c[z], ORDER[z]))
        out = cand[:2]
        add = [z for z in rank if z not in pool][:len(out)]
        res = [z for z in pool if z not in out] + add
        return res
    if kind == "v2":       # 剔：池中所有近3期出现过的；补足到6
        out = [z for z in pool if z in S3]
        add = [z for z in rank if z not in pool][:len(out)]
        return [z for z in pool if z not in out] + add
    if kind == "v3":       # 反向：剔池中「近3期没出现」且最热的2个
        cand = sorted([z for z in pool if z not in S3], key=lambda z: (-c[z], ORDER[z]))
        out = cand[:2]
        add = [z for z in rank if z not in pool][:len(out)]
        return [z for z in pool if z not in out] + add
    if kind == "v4":       # 剔池中10期最热的2个（马除外）
        cand = sorted([z for z in pool if z != "马"], key=lambda z: (-c[z], ORDER[z]))
        out = cand[:2]
        add = [z for z in rank if z not in pool][:len(out)]
        return [z for z in pool if z not in out] + add
    if kind == "v5":       # 剔池中10期最冷的2个（＝冷序最前两个）
        cand = sorted([z for z in pool if z != "马"], key=lambda z: (c[z], ORDER[z]))
        out = cand[:2]
        add = [z for z in rank if z not in pool][:len(out)]
        return [z for z in pool if z not in out] + add
    raise ValueError


NAMES = {"base": "基准 六肖（冷序+马）",
         "v1": "剔近3期最热的2肖，补冷序后2",
         "v2": "剔近3期出现过的全部肖，补足6",
         "v3": "反向：剔近3期没出现的最热2肖",
         "v4": "剔池中10期最热2肖（马除外）",
         "v5": "剔池中10期最冷2肖（＝冷序最前）"}

print("%-30s %-8s %-7s %-8s %-8s %s" % ("方案", "命中率", "均码", "每元", "平均重合", "每期换"))
print("-" * 78)
res = {}
for kind in ("base", "v1", "v2", "v3", "v4", "v5"):
    hit = 0
    tot = 0
    csum = 0
    same = Counter()
    prev = None
    for t in range(START, N):
        pk = variant(t, kind)
        k = sum(CNT[z] for z in pk)
        csum += k
        tot += 1
        if seq[t][3] in pk:
            hit += 1
        if prev is not None:
            same[len(set(pk) & set(prev))] += 1
        prev = pk
    rate = hit * 100.0 / tot
    avgk = csum / float(tot)
    ev = rate * 46.0 / avgk - 100
    st = sum(same.values())
    avg = sum(k * v for k, v in same.items()) / st
    print("%-30s %7.2f%% %6.2f %7.2f%% %7.2f %7.2f"
          % (NAMES[kind], rate, avgk, ev, avg, 6 - avg))
    res[kind] = dict(rate=rate, avgk=avgk, ev=ev, avg=avg,
                     dist={k: same[k] for k in same})

json.dump(res, open("six_swap.json", "w"), ensure_ascii=False)

print()
print("=== 336 期实算 ===")
for kind in ("base", "v1", "v2", "v3", "v4", "v5"):
    pk = variant(N, kind)
    nums = sorted(set(x for z in pk for x in ({"马": [1, 13, 25, 37, 49], "鼠": [7, 19, 31, 43],
                 "牛": [6, 18, 30, 42], "虎": [5, 17, 29, 41], "兔": [4, 16, 28, 40],
                 "龙": [3, 15, 27, 39], "蛇": [2, 14, 26, 38], "羊": [12, 24, 36, 48],
                 "猴": [11, 23, 35, 47], "鸡": [10, 22, 34, 46], "狗": [9, 21, 33, 45],
                 "猪": [8, 20, 32, 44]}[z])))
    print("  %-28s %s  (%d码)" % (NAMES[kind][:26], " ".join(pk), len(nums)))
