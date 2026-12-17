# -*- coding: utf-8 -*-
import json, statistics
from collections import Counter
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
te=[int(r["ns"]) for r in ao]; N=len(te)
P0=[v for v in range(1,50) if v%10 in (0,3,6,9)]
res={}; codes={}
def wt(c,k=3):
    tc={t:(sum(c[v] for v in (10,20,30,40)) if t==0 else sum(c[v] for v in range(t,50,10))) for t in range(10)}
    return sorted(range(10),key=lambda t:(-tc[t],t))[:k]
last=[]
for i in range(201,N):
    x=te[i]; allc=Counter(te[:i]); wgc=Counter(te[max(0,i-120):i])
    p0=sorted(sorted(P0,key=lambda v:(-allc[v],v))[:13])
    t120=wt(wgc,3); tier={t:j for j,t in enumerate(t120)}
    pw=sorted(sorted(range(1,50),key=lambda v:(tier.get(v%10,99),-allc[v],v))[:13])
    inter=sorted(set(p0)&set(pw))
    union=list(dict.fromkeys(p0+pw))
    u13=sorted(sorted(union,key=lambda v:(-allc[v],v))[:13])
    # 0369四尾 + w120三尾 并集7尾取13
    T=set((0,3,6,9))|set(t120)
    pool7=[v for v in range(1,50) if v%10 in T]
    u7=sorted(sorted(pool7,key=lambda v:(-allc[v],v))[:13])
    tests={"P1_0369热点13":p0,"P2_w120热尾13":pw,"M1_两者交集":inter,
           "M2_并集取最热13":u13,"M3_七尾并集取13":u7}
    for k,p in tests.items():
        if not p: continue
        res.setdefault(k,[0,0,0]); res[k][0]+= (x in p); res[k][1]+=1
        res[k][2]+= len(p)
print(f"{'方案':20s} {'命中率':>7} {'均码':>6} {'每元':>7}")
for k,(h,n,c) in sorted(res.items(),key=lambda kv:-(kv[1][0]/kv[1][1])):
    avg=c/n
    print(f"{k:20s} {h/n*100:5.2f}% {avg:6.1f} {h/n*100-avg/46*100:+6.2f}%")
