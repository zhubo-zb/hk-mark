# -*- coding: utf-8 -*-
import json, random, statistics
from collections import Counter
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
te=[int(r["ns"]) for r in ao]; N=len(te)
def hotp(c,pool,k=13): return sorted(sorted(pool,key=lambda x:(-c[x],x))[:k])
res={}
segs={}
for i in range(201,N):
    x=te[i]; allc=Counter(te[:i]); wgc=Counter(te[max(0,i-120):i])
    P0=[v for v in range(1,50) if v%10 in (0,3,6,9)]
    P1=[v for v in range(1,50) if v%10 in (1,4,7)]
    P2=[v for v in range(1,50) if v%10 in (2,5,8)]
    A=[v for v in range(1,50) if v%3==0]; B_=[v for v in range(1,50) if v%3==1]; C=[v for v in range(1,50) if v%3==2]
    def wt(c,k=3):
        tc={t:(sum(c[v] for v in (10,20,30,40)) if t==0 else sum(c[v] for v in range(t,50,10))) for t in range(10)}
        return sorted(range(10),key=lambda t:(-tc[t],t))[:k]
    t120=wt(wgc,3); tier={t:j for j,t in enumerate(t120)}
    base=sorted(sorted(range(1,50),key=lambda v:(tier.get(v%10,99),-allc[v],v))[:13])
    tests={
      "A_全号频次top13":hotp(allc,range(1,50)),
      "B_近120频次top13":hotp(wgc,range(1,50)),
      "C_尾0路(0369)热点13":hotp(allc,P0),
      "D_尾1路(147)热点13":hotp(allc,P1),
      "E_尾2路(258)热点13":hotp(allc,P2),
      "F_号0路(÷3余0)热点13":hotp(allc,A),
      "G_号1路热点13":hotp(allc,B_),
      "H_号2路热点13":hotp(allc,C),
      "I_w120热尾3":base,
    }
    for k,p in tests.items():
        h=1 if x in p else 0
        res.setdefault(k,[0,0,0,0]); res[k][0]+=h; res[k][1]+=1
        if i<=1123: res[k][2]+=h; segs.setdefault(k,[0,0]); segs[k][0]+=h; segs[k][1]+=1
        else: res[k][3]+=h
n=sum(1 for _ in range(201,N))
print(f"{'规则':22s} {'命中':>6} {'每元':>7} {'前段':>7} {'后段':>7}")
for k,(h,t,a,b) in sorted(res.items(),key=lambda kv:-(kv[1][0]/kv[1][1])):
    sa=segs[k][0]/segs[k][1]*100; sb=b/(t-a if False else (t-segs[k][1]))*100
    print(f"{k:22s} {h/t*100:5.2f}% {h/t*100-13/46*100:+6.2f}% {sa:6.2f}% {sb:6.2f}%")
# 0路 vs 理论
print()
for lab,P in [("尾0路",(0,3,6,9)),("尾1路",(1,4,7)),("尾2路",(2,5,8))]:
    cnt=sum(1 for x in te if x%10 in P)
    print(f"{lab} {cnt}/{N} = {cnt/N*100:.2f}%  (占号 {len([v for v in range(1,50) if v%10 in P])}/49 = {len([v for v in range(1,50) if v%10 in P])/49*100:.2f}%)")
for lab,r in [("号0路",0),("号1路",1),("号2路",2)]:
    cnt=sum(1 for x in te if x%3==r)
    print(f"{lab} {cnt}/{N} = {cnt/N*100:.2f}%  (占号 {len([v for v in range(1,50) if v%3==r])}/49)")
