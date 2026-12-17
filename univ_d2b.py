# -*- coding: utf-8 -*-
"""D2 到底是什么：逐年、近端、池成分拆解"""
import json, statistics
import numpy as np

ao = sorted(json.load(open("ao_all.json")), key=lambda r: (r["lotteryDate"], int(r["period"])))
te = [int(r["ns"]) for r in ao]
N = len(te); V = 49; START = 201
occ = np.zeros((N, V + 1), dtype=np.int32)
for i in range(N): occ[i, te[i]] = 1
P = np.vstack([np.zeros(V + 1, dtype=np.int32), np.cumsum(occ, axis=0)])
ALL = list(range(1, V + 1))

def pool(i, anchor=None, d=15):
    a = te[i-1] if anchor is None else anchor
    cand = [v for v in ALL if abs(v-a) > d]
    return sorted(cand, key=lambda v: (-int(P[i][v]), v))[:13]

# 逐年
yr = {}
for i in range(START, N):
    y = int(ao[i]["year"]); yr.setdefault(y, [0,0])
    yr[y][0] += 1 if te[i] in pool(i) else 0
    yr[y][1] += 1
print("D2 逐年:", {y: f"{v[0]/v[1]*100:.2f}%" for y,v in sorted(yr.items())})
print("   随机13基线 26.39%  理论 26.53%")

# 近端
for s in [1500, 1800, 2000]:
    h = sum(1 for i in range(s,N) if te[i] in pool(i)); t = N-s
    print(f"D2 从{s}期起: {h}/{t} = {h/t*100:.2f}%  每元{h/t*100-13/46*100:+.2f}%")

# 池成分：每个号被选中多少次，分 5 段
cnt = {v:0 for v in ALL}
for i in range(START, N):
    for v in pool(i): cnt[v] += 1
print("\nD2 池 5 段成分（占比）:")
tot = sum(cnt.values())
for a,b in [(1,10),(11,20),(21,30),(31,40),(41,49)]:
    s = sum(cnt[v] for v in range(a,b+1))
    print(f"  {a}-{b}: {s/tot*100:>5.2f}%   号码占位 {(b-a+1)/49*100:>5.2f}%")
print("  最常被押:", sorted(cnt, key=lambda v:-cnt[v])[:13])

# 同池去热：只用"远区所有号"随机/等权
import random
random.seed(3)
h=0;t=0
for i in range(START,N):
    a=te[i-1]; cand=[v for v in ALL if abs(v-a)>15]
    p=random.sample(cand,13); t+=1
    if te[i] in p: h+=1
print(f"\nD2 池去掉取热（纯随机）: {h}/{t} = {h/t*100:.2f}%")

# 对照：每期押"上次最久没出"的低段=f(锚)
# 最后：近 120 期 1-10 段占比
seg = te[-120:]
print(f"\n近120期 1-10 段出号 {sum(1 for x in seg if x<=10)}/120 = {sum(1 for x in seg if x<=10)/120*100:.2f}%")
seg = te[-300:]
print(f"近300期 1-10 段出号 {sum(1 for x in seg if x<=10)}/300 = {sum(1 for x in seg if x<=10)/300*100:.2f}%")
seg = te[-500:]
print(f"近500期 1-10 段出号 {sum(1 for x in seg if x<=10)}/500 = {sum(1 for x in seg if x<=10)/500*100:.2f}%")
