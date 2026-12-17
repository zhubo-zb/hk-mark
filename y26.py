# -*- coding: utf-8 -*-
import json
from collections import Counter, defaultdict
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
def hot2(t):
    b=BM[recs[t]["y"]];c=cnt(t)
    o=sorted(ALL,key=lambda x:(c[x],IX[x]))
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    hot=sorted(g,key=lambda x:(-c[x],IX[x]))[:2]
    pool=[x for x in o if x not in g]
    return [x for x in g if x not in hot]+pool[:2]
def addp(t,g,k):
    c=cnt(t); pool=[x for x in sorted(ALL,key=lambda x:(c[x],IX[x])) if x not in g]
    return g+pool[:k]

rows=[]
for i in range(200,N-1,2):
    if recs[i]["y"]!=2026: continue
    A=hot2(i); B=addp(i+1,hot2(i+1),2)
    a=recs[i]["te"] in set(A); b=recs[i+1]["te"] in set(B)
    rows.append(dict(p1=recs[i]["p"],d1=recs[i]["d"],t1=recs[i]["te"],n1=recs[i]["num"],
                     g1=A,p2=recs[i+1]["p"],d2=recs[i+1]["d"],t2=recs[i+1]["te"],n2=recs[i+1]["num"],
                     g2=B,h1=1 if a else 0,h2=1 if b else 0,ok=1 if (a or b) else 0,
                     hasbm=1 if BM[2026] in A else 0))
n=len(rows); ok=sum(r["ok"] for r in rows)
both=sum(1 for r in rows if r["h1"] and r["h2"]); o1=sum(1 for r in rows if r["h1"] and not r["h2"])
o2=sum(1 for r in rows if r["h2"] and not r["h1"]); nn=sum(1 for r in rows if not r["h1"] and not r["h2"])
print("=== 2026 年（1-11月，%d 组）==="%n)
print("  两期中 %d/%d = %.2f%%"%(ok,n,ok/n*100))
print("  都中 %d (%.2f%%) / 只中第1 %d (%.2f%%) / 只中第2 %d (%.2f%%) / 都没 %d (%.2f%%)"%(
    both,both/n*100,o1,o1/n*100,o2,o2/n*100,nn,nn/n*100))
print("  第1期(6肖) %d/%d = %.2f%%"%(sum(r["h1"] for r in rows),n,sum(r["h1"] for r in rows)/n*100))
print("  第2期(8肖) %d/%d = %.2f%%"%(sum(r["h2"] for r in rows),n,sum(r["h2"] for r in rows)/n*100))
print()
print("=== 分月 ===")
mm=defaultdict(lambda:[0,0,0])
for r in rows:
    k=r["d1"][:7]; mm[k][0]+=1; mm[k][1]+=r["ok"]; mm[k][2]+=r["h1"]
for k in sorted(mm):
    t,c,a=mm[k]; print("  %s  %2d组 中%2d = %5.2f%%   第1期中 %2d = %5.2f%%"%(k,t,c,c/t*100,a,a/t*100))
print()
print("=== 未中的组 ===")
for r in rows:
    if not r["ok"]:
        print("  第1期%s %s 六肖[%s] 特%s%s  |  第2期%s 八肖[%s] 特%s%s"%(
            r["p1"],r["d1"]," ".join(r["g1"]),r["t1"],r["n1"],
            r["p2"]," ".join(r["g2"]),r["t2"],r["n2"]))
print()
print("=== 最近 10 组 ===")
for r in rows[-10:]:
    print("  第1期%s 六肖[%s]→%s%s %s | 第2期%s 八肖[%s]→%s%s %s"%(
        r["p1"]," ".join(r["g1"]),r["t1"],r["n1"],"中" if r["h1"] else "未中",
        r["p2"]," ".join(r["g2"]),r["t2"],r["n2"],"中" if r["h2"] else "未中"))
json.dump(dict(rows=rows,n=n,ok=ok,both=both,o1=o1,o2=o2,nn=nn,
               mm={k:v for k,v in mm.items()}),open("y26.json","w"))
