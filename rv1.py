# -*- coding: utf-8 -*-
import json
from collections import Counter, defaultdict
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
te=[int(r["ns"]) for r in ao]; N=len(te)
P0=[v for v in range(1,50) if v%10 in (0,3,6,9)]
P1=[v for v in range(1,50) if v%10 in (1,4,7)]
P2=[v for v in range(1,50) if v%10 in (2,5,8)]
P369=[v for v in range(1,50) if v%10 in (3,6,9)]
res=defaultdict(lambda:[0,0,0])
def add(k,x,p):
    if not p: return
    res[k][0]+= (x in p); res[k][1]+=1; res[k][2]+=len(p)
miss={r:0 for r in (0,1,2)}
for i in range(201,N):
    x=te[i]; prev=te[i-1]; p2=te[i-2]
    allc=Counter(te[:i])
    hot=lambda pool,k=13: set(sorted(sorted(pool,key=lambda v:(-allc[v],v))[:k]))
    cold=lambda pool,k=13: set(sorted(sorted(pool,key=lambda v:(allc[v],v))[:k]))
    add("A1_0369热点13(正)",x,hot(P0,13))
    add("A2_147+258全部30码(反)",x,set(P1+P2))
    add("A3_147最热13(反)",x,hot(P1,13))
    add("A4_258最热13(反)",x,hot(P2,13))
    add("A5_147+258最热13(反)",x,hot(P1+P2,13))
    add("B1_0369最冷13(反转)",x,cold(P0,13))
    add("B2_仅尾369全15码",x,set(P369))
    add("B3_尾369最热13",x,hot(P369,13))
    add("B4_尾0专场(10,20,30,40)+补9",x,hot(P0,13))
    # C 号路
    Z={r:set(v for v in range(1,50) if v%3==r) for r in (0,1,2)}
    rp=prev%3; same=set(Z[rp]); diff=set(Z[(rp+1)%3])|set(Z[(rp+2)%3])
    add("C1_押与上期同路16-17码",x,same)
    add("C2_押与上期不同路全部(反)",x,diff)
    add("C3_同路最热13",x,hot(same,13))
    add("C4_不同路最热13(反)",x,hot(diff,13))
    rr3=(p2%3,prev%3)
    cand=[r for r in (0,1,2) if r not in rr3]
    if len(cand)==1: add("C5_两期同路则押第三路",x,Z[cand[0]])
    else:
        c=Counter([te[i-3]%3,te[i-2]%3,te[i-1]%3])
        r=max(c,key=lambda k:c[k] if False else c[k])
        add("C5_两期同路则押第三路",x,set(Z[r]))
    # D 跨度
    d=abs(prev-p2)
    near=[v for v in range(1,50) if abs(v-prev)<=d]; far=[v for v in range(1,50) if abs(v-prev)>d]
    add("D1_押与上期跨度以内(靠近期)",x,hot(near,13))
    add("D2_押跨度以外(远离)(反)",x,hot(far,13))
for k,(h,n,c) in sorted(res.items(),key=lambda kv:-(kv[1][0]/kv[1][1])):
    avg=c/n
    print(f"{k:28s} {h/n*100:6.2f}%  均码{avg:5.1f}  每元{h/n*100-avg/46*100:+7.2f}%")
