# -*- coding: utf-8 -*-
import json
from collections import Counter
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ao=json.load(open("ao_all.json"))
ao=sorted(ao,key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(d=r["lotteryDate"],y=int(r["year"]),te=int(r["ns"])) for r in ao]
N=len(recs)
CNY={2020:"2020-01-25",2021:"2021-02-12",2022:"2022-02-01",2023:"2023-01-22",2024:"2024-02-10",2025:"2025-01-29",2026:"2026-02-17"}
Z=["马","蛇","龙","兔","虎","牛","鼠","猪","狗","鸡","猴","羊"]
def sx(n,d):
    y=int(d[:4]); yy=y if d>=CNY[y] else y-1
    return Z[((n-1)%12+(2026-yy)%12)%12]
NMB={y:{s:[n for n in range(1,50) if sx(n,f"{y}-06-01")==s] for s in ALL} for y in range(2020,2027)}
c=Counter(); res={"TAIL3C13":0,"TAIL3BM":0,"TAIL3C13SX":0}; n=0
for i in range(200,N):
    r=recs[i]; te=r["te"]; y=r["y"]
    if sum(c.values())>0:
        def tf(t): return sum(c[x] for x in range(1,50) if x%10==t)
        topt=sorted(range(10),key=lambda t:(-tf(t),t))[:3]
        t3=[x for x in range(1,50) if x%10 in topt]
        bm=set(NMB[y][BM[y]])
        cut=sorted(t3,key=lambda x:(c[x],x))[:2]
        p1=[x for x in t3 if x not in cut]
        cand=[x for x in t3 if x not in bm]
        cut2=sorted(cand,key=lambda x:(c[x],x))[:2]
        p2=[x for x in t3 if x not in cut2][:13]
        n+=1
        if te in p1: res["TAIL3C13"]+=1
        if te in p2: res["TAIL3BM"]+=1
    c[r["te"]]+=1
print("n",n)
for k,v in res.items():
    if "SX" in k: continue
    print(f"{k} {v}/{n} {v/n*100:.2f}% 每元{v/n*100-13/46*100:+.2f}%")
# 335 期
def tf2(t): return sum(c[x] for x in range(1,50) if x%10==t)
topt=sorted(range(10),key=lambda t:(-tf2(t),t))
print("尾频:",[(t,tf2(t)) for t in topt])
t3=sorted([x for x in range(1,50) if x%10 in topt[:3]])
print("3热尾15码:",t3,[(x,c[x]) for x in t3])
bm=set(NMB[2026]["马"])
cut=sorted(t3,key=lambda x:(c[x],x))[:2]
print("砍:",cut,"→",[x for x in t3 if x not in cut])
cand=[x for x in t3 if x not in bm]
cut2=sorted(cand,key=lambda x:(c[x],x))[:2]
print("本命保护砍:",cut2,"→",[x for x in t3 if x not in cut2][:13])
json.dump(dict(topt=[(t,tf2(t)) for t in topt],t3=t3,c15=[[x,c[x]] for x in t3],cut=cut,pool13=[x for x in t3 if x not in cut]),open("imp3.json","w"),ensure_ascii=False)
