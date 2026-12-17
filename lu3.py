# -*- coding: utf-8 -*-
import json
from collections import Counter, defaultdict
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
te=[int(r["ns"]) for r in ao]; N=len(te)
def hot(c,k=13): return sorted(c,key=lambda x:(-c[x],x))[:k]
def wt(c,k=3):
    tc={t:(sum(c[v] for v in (10,20,30,40)) if t==0 else sum(c[v] for v in range(t,50,10))) for t in range(10)}
    return sorted(range(10),key=lambda t:(-tc[t],t))[:k]
res=defaultdict(lambda:[0,0])  # hits, n
segA=defaultdict(lambda:[0,0]); segB=defaultdict(lambda:[0,0])
miss={r:0 for r in (0,1,2)}
trig=defaultdict(int)
for i in range(201,N):
    x=te[i]
    allc=Counter(te[:i]); wgc=Counter(te[max(0,i-120):i])
    t120=wt(wgc,3); tier={t:j for j,t in enumerate(t120)}
    base=sorted(sorted(range(1,50),key=lambda v:(tier.get(v%10,99),-allc[v],v))[:13])
    tcum=wt(allc,4); tierc={t:j for j,t in enumerate(tcum)}
    base4=sorted(sorted(range(1,50),key=lambda v:(tierc.get(v%10,99),-allc[v],v))[:13])
    t0=[0,3,6,9]; tier0={t:j for j,t in enumerate(t0)}
    l8=sorted(sorted(range(1,50),key=lambda v:(tier0.get(v%10,99),-allc[v],v))[:13])
    t147=[1,4,7]; tier1={t:j for j,t in enumerate(t147)}
    l8b=sorted(sorted(range(1,50),key=lambda v:(tier1.get(v%10,99),-allc[v],v))[:13])
    t258=[2,5,8]; tier2={t:j for j,t in enumerate(t258)}
    l8c=sorted(sorted(range(1,50),key=lambda v:(tier2.get(v%10,99),-allc[v],v))[:13])
    tests={"B0_w120热尾(3尾)":base,"C1_累计4热尾":base4,"L8_尾0路(0,3,6,9)":l8,
           "L8b_尾1路(1,4,7)":l8b,"L8c_尾2路(2,5,8)":l8c}
    # 连未出规则
    c5=[r for r in (0,1,2) if miss[r]>=5]; c10=[r for r in (0,1,2) if miss[r]>=10]
    Z={r:[v for v in range(1,50) if v%3==r] for r in (0,1,2)}
    if c10:
        r=max(c10,key=lambda r:miss[r]); trig["L4_连10"]+=1
        pz=Z[r]
        tests["L4_连10押全路"]=pz
    if c5:
        r=max(c5,key=lambda r:miss[r]); trig["L3_连5"]+=1
        tests["L3_连5押该路13"]=sorted(hot(Counter({v:allc[v] for v in Z[r]}),13))
    for k,p in tests.items():
        h=1 if x in p else 0
        res[k][0]+=h; res[k][1]+=1
        (segA if i<=1123 else segB)[k][0]+=h
        (segA if i<=1123 else segB)[k][1]+=1
    for r in (0,1,2):
        if x%3==r: miss[r]=0
        else: miss[r]+=1
print("触发次数",dict(trig))
print(f"{'规则':22s} {'命中':>6} {'每元':>7} {'前段':>7} {'后段':>7}")
for k,(h,n) in sorted(res.items(),key=lambda kv:-(kv[1][0]/kv[1][1])):
    if n<100: continue
    a=segA[k][0]/segA[k][1]*100 if segA[k][1] else 0
    b=segB[k][0]/segB[k][1]*100 if segB[k][1] else 0
    print(f"{k:22s} {h/n*100:5.2f}% {h/n*100-13/46*100:+6.2f}% {a:6.2f}% {b:6.2f}%  (n={n})")
