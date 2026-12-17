# -*- coding: utf-8 -*-
import json
from collections import Counter
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
te=[int(r["ns"]) for r in ao]; N=len(te)
def bS(x): return "S" if x<=24 else "L"
def wt(c,k=3):
    tc={t:(sum(c[x] for x in (10,20,30,40)) if t==0 else sum(c[x] for x in range(t,50,10))) for t in range(10)}
    return sorted(range(10),key=lambda t:(-tc[t],t))[:k]
KS=[13,15,17,19,21,23,25,27]
hit={k:0 for k in KS}; hitZ={k:0 for k in KS}; n=0
for i in range(201,N):
    x=te[i]
    wgc=Counter(te[max(0,i-120):i]); allc=Counter(te[:i])
    tails=wt(wgc,8)
    tier={t:j for j,t in enumerate(tails)}
    order=sorted(range(1,50),key=lambda v:(tier.get(v % 10,99),-allc[v],v))
    for k in KS:
        if x in order[:k]: hit[k]+=1
    n+=1
print("码数  命中率   每元     平衡线")
for k in KS:
    r=hit[k]/n*100; bal=k/46*100
    print(f"{k:3d}  {r:6.2f}%  {r-bal:+6.2f}%  {bal:.2f}%")
# 大小分区 13 码
hS=hL=0; m=0
for i in range(201,N):
    x=te[i]; allc=Counter(te[:i])
    pS=sorted(range(1,25),key=lambda v:(-allc[v],v))[:13]
    pL=sorted(range(25,50),key=lambda v:(-allc[v],v))[:13]
    hS+= x in pS; hL+= x in pL; m+=1
print(f"纯小号热13 {hS/m*100:.2f}%  纯大号热13 {hL/m*100:.2f}%  (n={m})")
