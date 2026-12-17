# -*- coding: utf-8 -*-
"""D2（远离上期特码）的严格验证"""
import json, statistics, random
import numpy as np

ao = sorted(json.load(open("ao_all.json")), key=lambda r: (r["lotteryDate"], int(r["period"])))
te = [int(r["ns"]) for r in ao]
N = len(te)
V = 49
START = 201

occ = np.zeros((N, V + 1), dtype=np.int32)
for i in range(N):
    occ[i, te[i]] = 1
P = np.vstack([np.zeros(V + 1, dtype=np.int32), np.cumsum(occ, axis=0)])
ALL = list(range(1, V + 1))


def pick(cand, freq, k=13):
    return sorted(cand, key=lambda v: (-int(freq[v]), v))[:k]


def far_pool(i, anchor, d=15, k=13):
    cand = [v for v in ALL if abs(v - anchor) > d]
    return pick(cand, P[i], k)


def near_pool(i, anchor, d=15, k=13):
    cand = [v for v in ALL if abs(v - anchor) <= d]
    return pick(cand, P[i], k)


def run(fn):
    h = 0
    t = 0
    R = []
    cur = 0
    for i in range(START, N):
        p = fn(i)
        if not p:
            continue
        t += 1
        if te[i] in p:
            h += 1
            if cur:
                R.append(cur)
                cur = 0
        else:
            cur += 1
    if cur:
        R.append(cur)
    return h, t, (h / t * 100 if t else 0), (max(R) if R else 0), (statistics.mean(R) if R else 0)


print("=== 1. d 敏感性（锚 = 上期特码）===")
for d in [5, 8, 10, 12, 15, 18, 20, 24]:
    h, t, r, L, mr = run(lambda i, d=d: far_pool(i, te[i - 1], d))
    h2, _, r2, L2, _ = run(lambda i, d=d: near_pool(i, te[i - 1], d))
    print(f"  d={d:>2}  远区 {r:>6.2f}% (码{h and ''}{len(far_pool(START, te[START-1], d))})   近区 {r2:>6.2f}%   差 {r-r2:>+5.2f}")

print()
print("=== 2. 随机锚点对照（同一套规则，锚点换成随机号）===")
random.seed(7)
for tag, keyf in [("锚=上期特码", lambda i: te[i - 1]),
                  ("锚=上上期特码", lambda i: te[i - 2] if i >= 2 else 25),
                  ("锚=随机号", lambda i: random.randint(1, V)),
                  ("锚=固定25", lambda i: 25),
                  ("锚=上期第一个平码", lambda i: int(ao[i - 1]["numberList"][0]["number"]))]:
    h, t, r, L, mr = run(lambda i, k=keyf: far_pool(i, k(i), 15))
    print(f"  {tag:<12} 远区 {r:>6.2f}%  最长连错 {L:>2}")

print()
print("=== 3. 分块稳定性（锚=上期特码, d=15）===")
segs = [(201, 750), (750, 1300), (1300, 1850), (1850, N)]
for a, b in segs:
    h = t = 0
    for i in range(a, b):
        p = far_pool(i, te[i - 1], 15)
        t += 1
        if te[i] in p:
            h += 1
    print(f"  第{a}-{b-1}期: {h}/{t} = {h/t*100:.2f}%")

print()
print("=== 4. 关键：锚点邻近 vs 远处的原始出号率（不选号，直接统计）===")
for d in [5, 10, 15]:
    f = n = 0
    tf = tn = 0
    for i in range(START, N):
        dv = abs(te[i] - te[i - 1])
        if dv > d:
            f += 1
        tf += 1
        n = 0
    # 直接算：|本期 - 上期| 的分布
    ds = [abs(te[i] - te[i - 1]) for i in range(START, N)]
    print(f"  |本期−上期| 均值 {statistics.mean(ds):.2f}  中位 {statistics.median(ds)}  >15 占 {sum(1 for x in ds if x>15)/len(ds)*100:.1f}%")
    print(f"    理论（全49均匀）: 均值 {statistics.mean([abs(a-b) for a in range(1,50) for b in range(1,50)]):.2f}  >15 占 {sum(1 for a in range(1,50) for b in range(1,50) if abs(a-b)>15)/2401*100:.1f}%")
    break

print()
print("=== 5. 重号与邻近号真实频率 ===")
same = sum(1 for i in range(START, N) if te[i] == te[i - 1])
adj = sum(1 for i in range(START, N) if 0 < abs(te[i] - te[i - 1]) <= 3)
print(f"  重号 {same}/{N-START} = {same/(N-START)*100:.2f}%  (理论 2.04%)")
print(f"  ±1~3 {adj}/{N-START} = {adj/(N-START)*100:.2f}%  (理论 {6/49*100:.2f}%)")

print()
print("=== 6. 下期 D2 池（锚=333期特43, d=15）===")
p = far_pool(N, te[N - 1], 15)
print("  远区候选数", len([v for v in ALL if abs(v - 43) > 15]), "池:", p)
print("  近区:", [v for v in ALL if abs(v - 43) <= 15])
