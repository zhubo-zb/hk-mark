# -*- coding: utf-8 -*-
import json
from collections import Counter
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IX={x:i for i,x in enumerate(ALL)}
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(d=r["lotteryDate"],y=int(r["year"]),p=int(r["period"]),
           te=r["numberList"][6]["shengXiao"],num=r["numberList"][6]["number"]) for r in ao]
N=len(recs)
def cnt(t,fk=10):
    c=Counter()
    for r in recs[:t][-fk:]: c[r["te"]]+=1
    return c
def o_(t): return sorted(ALL,key=lambda x:(cnt(t)[x],IX[x]))
def coldn(t,n): return o_(t)[:n]
def hot2(t):
    b=BM[recs[t]["y"]];c=cnt(t);o=o_(t)
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    hot=sorted(g,key=lambda x:(-c[x],IX[x]))[:2]
    pool=[x for x in o if x not in g]
    return [x for x in g if x not in hot]+pool[:2]

def stat(fa,fb,S):
    seq=[];num=0
    for i in S:
        A=fa(i); B=fb(i); a=recs[i]["te"] in set(A); b=recs[i+1]["te"] in set(B)
        seq.append(1 if (a or b) else 0); num+=len(A)+len(B)
    ok=sum(seq);n=len(seq);mx=0;cur=0;dist=Counter()
    for v in seq:
        if not v: cur+=1
        else:
            if cur: dist[cur]+=1
            cur=0
        mx=max(mx,cur)
    if cur: dist[cur]+=1
    return dict(ok=ok,n=n,p=ok/n*100,miss=n-ok,mx=mx,dist=dict(sorted(dist.items())),av=num/(2*n))

G26=[i for i in range(200,N-1,2) if recs[i]["y"]==2026]
GALL=list(range(200,N-1,2))
rows=[]
for a in [6,7,8,9,10,11]:
    for b in range(max(6,a),13):
        f1=(lambda i,a=a: hot2(i)) if a==6 else (lambda i,a=a: coldn(i,a))
        f2=(lambda i,b=b: coldn(i,b))
        r26=stat(f1,f2,G26); ra=stat(f1,f2,GALL)
        rows.append(dict(a=a,b=b,av=r26["av"],p26=r26["p"],m26=r26["miss"],l26=r26["mx"],
                         pall=ra["p"],mall=ra["miss"],lall=ra["mx"],d26=r26["dist"],dall=ra["dist"]))
rows.sort(key=lambda r:(r["lall"],r["mall"],r["av"]))
print("第1期  第2期 | 均码 | 2026命中 未中 连 | 全量命中 未中 连 | 全量连败分布")
print("-"*104)
for r in rows[:26]:
    print("  %2d肖  %2d肖 | %4.2f | %5.2f%% %2d %d | %5.2f%% %3d %d | %s"%(
        r["a"],r["b"],r["av"],r["p26"],r["m26"],r["l26"],r["pall"],r["mall"],r["lall"],r["dall"]))
json.dump(rows,open("pareto.json","w"),ensure_ascii=False)
