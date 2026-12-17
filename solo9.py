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
def cold_n(t,n):
    """近10期最冷的 n 个肖"""
    c=cnt(t)
    return [x for x in sorted(ALL,key=lambda x:(c[x],IX[x]))][:n]
def hot2(t):
    b=BM[recs[t]["y"]];c=cnt(t)
    o=sorted(ALL,key=lambda x:(c[x],IX[x]))
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    hot=sorted(g,key=lambda x:(-c[x],IX[x]))[:2]
    pool=[x for x in sorted(ALL,key=lambda x:(c[x],IX[x])) if x not in g]
    return [x for x in g if x not in hot]+pool[:2]

START=200
allidx=list(range(START,N))
print("全量期数（从索引200起）:", len(allidx))
print()
print("=== 单独打 N 肖：每一期都押（无条件，不依赖第1期）===")
for n in [6,7,8,9,10,11]:
    o=0
    for i in allidx:
        g=cold_n(i,n)
        if recs[i]["te"] in set(g): o+=1
    print("  最冷 %2d 肖  中 %4d/%d = %5.2f%%   号码 %2d" % (n, o, len(allidx), o/len(allidx)*100, (n-1)*4+(5 if BM[recs[0]['y']] else 4)))
print()
print("=== 对照：9肖在这两组里的表现 ===")
groups=[i for i in range(200,N-1,2)]
A=[i for i in groups if recs[i]["te"] in set(hot2(i))]
B=[i for i in groups if recs[i]["te"] not in set(hot2(i))]
for nm,S in [("A 第1期中的期(573)",A),("B 第1期没中的期(551)",B)]:
    o=0
    for i in S:
        t=i+1
        if t>=N: continue
        g=cold_n(t,9)
        if recs[t]["te"] in set(g): o+=1
    print("  %s  → 9肖中 %d/%d = %5.2f%%" % (nm,o,len(S),o/len(S)*100))
print()
print("=== 9肖单押 分年（所有期，每期都押）===")
yr=defaultdict(lambda:[0,0])
for i in allidx:
    g=cold_n(i,9)
    y=recs[i]["y"]; yr[y][0]+=1
    if recs[i]["te"] in set(g): yr[y][1]+=1
for y in sorted(yr):
    t,c=yr[y]; print("  %d  %d/%d = %5.2f%%" % (y,c,t,c/t*100))
print()
print("=== 9肖单押 号码数确认（马年）===")
g=cold_n(N-1,9)
print("  最近一期算出的9肖:", " ".join(g))
bm=BM[2026]
print("  含本命肖马:", bm in g, "→ 号码数", sum(5 if x==bm else 4 for x in g))
print()
print("=== 9肖单押 最近 15 期 ===")
for i in allidx[-15:]:
    g=cold_n(i,9)
    print("  %s期 %s  9肖[%s] → 特%s%s  %s" % (recs[i]["p"],recs[i]["d"]," ".join(g),recs[i]["te"],recs[i]["num"],
          "中" if recs[i]["te"] in set(g) else "未中"))
print()
# 最长连败
hit=[1 if recs[i]["te"] in set(cold_n(i,9)) else 0 for i in allidx]
mx=0;cur=0;dist=Counter()
for v in hit:
    if not v: cur+=1
    else:
        if cur: dist[cur]+=1
        cur=0
    mx=max(mx,cur)
if cur: dist[cur]+=1
print("9肖单押 最长连败 %d 期  连败分布 %s" % (mx, dict(sorted(dist.items()))))
