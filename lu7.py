# -*- coding: utf-8 -*-
import json, itertools, numpy as np
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
te=[int(r["ns"]) for r in ao]; N=len(te)
F=np.zeros((N,50),dtype=np.int32); c=np.zeros(50,dtype=np.int32)
for i in range(N):
    F[i]=c; c[te[i]]+=1
def evaluate(T,a,b):
    idx=np.array([v for v in range(1,50) if v%10 in T]); h=0
    for i in range(a,b):
        sc=F[i][idx]; top=idx[np.argpartition(-sc,12)[:13]]
        if te[i] in top: h+=1
    return h/(b-a)*100
combos=list(itertools.combinations(range(10),4))
A0,A1=201,1124; B0,B1=1124,N
best=None
for T in combos:
    r=evaluate(T,A0,A1)
    if best is None or r>best[0]: best=(r,T)
print(f"前半段(201-1123)最优组合: {best[1]} {best[0]:.2f}%")
T=best[1]
print(f"用 {T} 测后半段(1124-2447): {evaluate(T,B0,B1):.2f}%")
print(f"后半段 0369: {evaluate((0,3,6,9),B0,B1):.2f}%")
print(f"后半段 全49随机理论: 26.53%")
# 逐年前瞻：用之前所有期选最优，测下一年
print()
yrs=sorted({int(r["year"]) for r in ao})
for y in yrs[1:]:
    idxs=[i for i in range(N) if int(ao[i]["year"])<y and i>=201]
    ids=[i for i in range(N) if int(ao[i]["year"])==y]
    if not idxs or not ids: continue
    a,b=min(idxs),max(idxs)+1
    bb=None
    for T in combos:
        r=evaluate(T,a,b)
        if bb is None or r>bb[0]: bb=(r,T)
    out=evaluate(bb[1],min(ids),max(ids)+1)
    base=evaluate((0,3,6,9),min(ids),max(ids)+1)
    print(f"{y}: 选{bb[1]} 当年 {out:.2f}% | 0369 {base:.2f}% | 期数 {len(ids)}")
# 全期 3 尾 / 5 尾最优
for K in (3,5):
    cb=list(itertools.combinations(range(10),K))
    best=None
    for T in cb:
        r=evaluate(T,201,N)
        if best is None or r>best[0]: best=(r,T)
    print(f"\n{K} 尾最优 {best[1]} {best[0]:.2f}%")
