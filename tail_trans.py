# -*- coding: utf-8 -*-
"""上期尾→下期尾 转移；期号→开奖号 关联"""
import json, statistics
from collections import Counter, defaultdict
import numpy as np

ao = sorted(json.load(open("ao_all.json")), key=lambda r: (r["lotteryDate"], int(r["period"])))
te = [int(r["ns"]) for r in ao]
per = [int(r["period"]) for r in ao]
N = len(te)
START = 201

def chi2(obs):
    obs = np.array(obs, dtype=float)
    rs = obs.sum(1, keepdims=True); cs = obs.sum(0, keepdims=True); tot = obs.sum()
    exp = rs @ cs / tot
    return float(((obs - exp) ** 2 / np.where(exp == 0, 1, exp)).sum()), (obs.shape[0]-1)*(obs.shape[1]-1)

print("=== 1. 上期特码尾 → 下期特码尾 转移矩阵（全 2248 期）===")
M = np.zeros((10, 10), dtype=int)
for i in range(START, N):
    M[te[i-1] % 10][te[i] % 10] += 1
print("       " + "".join(f"{c:>6}" for c in range(10)) + "   合计")
for r in range(10):
    print(f"  上{r}  " + "".join(f"{M[r][c]:>6}" for c in range(10)) + f"{M[r].sum():>7}")
print("  合计 " + "".join(f"{M[:,c].sum():>6}" for c in range(10)))
c2, df = chi2(M)
print(f"  卡方 {c2:.2f}  df={df}  临界(0.05)≈103.0  临界(0.01)≈113.5")

print()
print("=== 2. 行内最大偏离（标准化残差）===")
exp = np.outer(M.sum(1), M.sum(0)) / M.sum()
res = (M - exp) / np.sqrt(exp)
flat = [(res[r][c], r, c, M[r][c], exp[r][c]) for r in range(10) for c in range(10)]
flat.sort(key=lambda x: -abs(x[0]))
for z, r, c, o, e in flat[:10]:
    print(f"  上期尾{r} → 下期尾{c}: 实际{o:>4} 期望{e:>7.1f}  z={z:>+5.2f}")

print()
print("=== 3. 重尾 / 邻尾 / 隔位（上期尾 vs 下期尾 距离）===")
D = Counter((te[i] % 10 - te[i-1] % 10) % 10 for i in range(START, N))
n = N - START
for k in range(10):
    print(f"  Δ={k}(尾{te[0]%10 if False else ''}{k:>2}): {D[k]:>4}  {D[k]/n*100:>5.2f}%  期望 10.00%")
same = D[0]
print(f"  重尾率 {same}/{n} = {same/n*100:.2f}%  理论 10.00%")
near = D[1] + D[9]
print(f"  相邻尾(±1) {near}/{n} = {near/n*100:.2f}%  理论 20.00%")

print()
print("=== 4. 逐年重尾率 ===")
byyear = defaultdict(lambda: [0, 0])
for i in range(START, N):
    y = int(ao[i]["year"])
    byyear[y][1] += 1
    if te[i] % 10 == te[i-1] % 10:
        byyear[y][0] += 1
for y in sorted(byyear):
    a, b = byyear[y]
    print(f"  {y}: {a}/{b} = {a/b*100:.2f}%")

print()
print("=== 5. 期号尾 → 特码尾（年内期号 period）===")
M2 = np.zeros((10, 10), dtype=int)
for i in range(START, N):
    M2[per[i] % 10][te[i] % 10] += 1
c2b, df2 = chi2(M2)
print(f"  卡方 {c2b:.2f}  df={df2}  临界(0.05)≈103.0")
exp2 = np.outer(M2.sum(1), M2.sum(0)) / M2.sum()
res2 = (M2 - exp2) / np.sqrt(exp2)
flat2 = [(res2[r][c], r, c, M2[r][c], exp2[r][c]) for r in range(10) for c in range(10)]
flat2.sort(key=lambda x: -abs(x[0]))
for z, r, c, o, e in flat2[:6]:
    print(f"  期尾{r} → 特码尾{c}: 实际{o:>4} 期望{e:>7.1f}  z={z:>+5.2f}")

print()
print("=== 6. 期号尾 → 特码大小/单双/段位 ===")
for tag, f in [("大小(>=25)", lambda v: 1 if v >= 25 else 0),
               ("单双", lambda v: v % 2),
               ("段位(0:1-10,1:11-20,2:21-30,3:31-40,4:41-49)", lambda v: 0 if v<=10 else (1 if v<=20 else (2 if v<=30 else (3 if v<=40 else 4))))]:
    k = 2 if "大小" in tag or "单双" in tag else 5
    T = np.zeros((10, k), dtype=int)
    for i in range(START, N):
        T[per[i] % 10][f(te[i])] += 1
    c3, d3 = chi2(T)
    print(f"  {tag}: 卡方 {c3:.2f} df={d3} 临界≈{16.9 if d3==9 else (26.3 if d3==36 else 0)}")

print()
print("=== 7. 全局序号 seq → 特码 的各种取模 ===")
for m in [10, 12, 49, 7, 5, 4, 3, 2]:
    T = np.zeros((m, min(m, 10)), dtype=int)
    for i in range(START, N):
        T[i % m][te[i] % 10] += 1
    c4, d4 = chi2(T)
    print(f"  seq%{m:<3} 分组 → 特码尾: 卡方 {c4:>7.2f} df={d4:<3}")

print()
print("=== 8. 期号数字和 → 特码尾 ===")
T = np.zeros((10, 10), dtype=int)
for i in range(START, N):
    s = sum(int(ch) for ch in str(per[i])) % 10
    T[s][te[i] % 10] += 1
c5, d5 = chi2(T)
print(f"  卡方 {c5:.2f} df={d5}")
