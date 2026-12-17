# -*- coding: utf-8 -*-
import json, itertools, numpy as np
from collections import Counter
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
te=[int(r["ns"]) for r in ao]; N=len(te)
start=201
# 累计频次矩阵
F=np.zeros((N,50),dtype=np.int32)
cnt=np.zeros(50,dtype=np.int32)
for i in range(N):
    F[i]=cnt
    cnt[te[i]]+=1
tails=list(range(10))
combos=list(itertools.combinations(tails,4))
print("组合数",len(combos))
res=[]
for T in combos:
    nums=[v for v in range(1,50) if v%10 in T]
    idx=np.array(nums)
    hits=0
    for i in range(start,N):
        sc=F[i][idx]
        top=idx[np.argpartition(-sc,12)[:13]]
        if te[i] in top: hits+=1
    res.append((hits/(N-start)*100, T, len(nums)))
res.sort(reverse=True)
print(f"{'排名':>4} {'组合':>14} {'页数':>4} {'命中率':>7}")
for r,(rate,T,k) in enumerate(res[:12],1):
    print(f"{r:4d} {'+'.join(map(str,T)):>14} {k:4d} {rate:6.2f}%")
for r,(rate,T,k) in enumerate(res,1):
    if T==(0,3,6,9): print(f"... 0369 排第 {r} / {len(res)}，{rate:.2f}%")
print(f"210 组：均值 {np.mean([x[0] for x in res]):.2f}%  标准差 {np.std([x[0] for x in res]):.2f}%  最高 {res[0][0]:.2f}%  最低 {res[-1][0]:.2f}%")
json.dump([[r,list(T)] for r,T,k in res],open("lu_combo.json","w"),ensure_ascii=False)
