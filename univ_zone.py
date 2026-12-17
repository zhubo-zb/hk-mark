# -*- coding: utf-8 -*-
"""号码分区偏差的稳定性与样本外检验"""
import json, statistics
import numpy as np

ao = sorted(json.load(open("ao_all.json")), key=lambda r: (r["lotteryDate"], int(r["period"])))
te = [int(r["ns"]) for r in ao]
N = len(te)
BINS = [(1,10),(11,20),(21,30),(31,40),(41,49)]
ALL = range(1, 50)

print("=== 1. 逐年分区出号率 ===")
print(f"{'年':<6}" + "".join(f"{a}-{b:<3}" for a,b in BINS) + "   样本")
yrs = {}
for i, r in enumerate(ao):
    yrs.setdefault(int(r["year"]), []).append(te[i])
for y in sorted(yrs):
    v = yrs[y]
    row = f"{y:<6}"
    for a,b in BINS:
        c = sum(1 for x in v if a<=x<=b)
        row += f"{c/len(v)*100:>6.2f}"
    print(row + f"   {len(v)}")
print(f"{'全期':<6}" + "".join(f"{sum(1 for x in te if a<=x<=b)/N*100:>6.2f}" for a,b in BINS))

print()
print("=== 2. 1-10 段：滚动 365 期占比 ===")
w = 365
for s in range(0, N-w, w):
    seg = te[s:s+w]
    c = sum(1 for x in seg if x<=10)
    print(f"  第{s}-{s+w-1}期: {c/w*100:.2f}%  ({c}/{w})")

print()
print("=== 3. 1-10 段样本外检验 ===")
for cut in [800, 1000, 1200, 1500]:
    a = sum(1 for x in te[:cut] if x<=10)/cut*100
    b = sum(1 for x in te[cut:] if x<=10)/(N-cut)*100
    print(f"  前{cut}期 {a:.2f}%  →  后{N-cut}期 {b:.2f}%   (理论 20.41%)")

print()
print("=== 4. 5 段卡方 ===")
obs = [sum(1 for x in te if a<=x<=b) for a,b in BINS]
exp = [N*(b-a+1)/49 for a,b in BINS]
chi = sum((o-e)**2/e for o,e in zip(obs,exp))
print(f"  观测 {obs}")
print(f"  期望 {[round(e,1) for e in exp]}")
print(f"  卡方 {chi:.2f} (df=4, 临界 9.49 @0.05)")

print()
print("=== 5. 1-10 段逐期回测 ===")
S10 = set(range(1,11))
for start in [201, 500, 1000, 1500]:
    h = sum(1 for i in range(start,N) if te[i] in S10)
    t = N-start
    print(f"  从第{start}期起: {h}/{t} = {h/t*100:.2f}%  每元{h/t*100-10/46*100:+.2f}%")

print()
print("=== 6. 1-10 段连错 ===")
hits=[1 if te[i] in S10 else 0 for i in range(201,N)]
R=[];cur=0
for x in hits:
    if x:
        if cur: R.append(cur); cur=0
    else: cur+=1
if cur: R.append(cur)
idx=[i for i,x in enumerate(hits) if x]
G=[idx[0]+1]+[idx[i]-idx[i-1] for i in range(1,len(idx))]+[len(hits)-idx[-1]]
print(f"  最长连错 {max(R)}  平均连错 {statistics.mean(R):.2f}  平均间隔 {statistics.mean(G):.2f}  3期内中 {sum(1 for g in G if g<=3)/len(G)*100:.1f}%")
from collections import Counter
print("  连错分布", dict(sorted(Counter(R).items())))

print()
print("=== 7. 细分：单个号的全期热区 ===")
c=[0]*50
for x in te: c[x]+=1
for a,b in BINS:
    tot=sum(c[a:b+1]); print(f"  {a}-{b}: 合计 {tot}  均值 {tot/(b-a+1):.1f}   明细 {c[a:b+1]}")
