# -*- coding: utf-8 -*-
import json, math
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
def numof(g,y):
    bm=BM[y]; return sum(5 if x==bm else 4 for x in g)
START=200
allidx=list(range(START,N))
groups=[i for i in range(200,N-1,2)]
A=[i for i in groups if recs[i]["te"] in set(hot2(i))]
B=[i for i in groups if recs[i]["te"] not in set(hot2(i))]

print("=== 单押 N 肖（每期都押）===")
solo={}
for n in [9,10,11,12]:
    o=sum(1 for i in allidx if recs[i]["te"] in set(cold_n(i,n)))
    solo[n]=(o,len(allidx),o/len(allidx)*100)
    print("  %2d肖  中 %4d/%d = %5.2f%%   均码 %4.1f" % (n,o,len(allidx),o/len(allidx)*100,
          sum(numof(cold_n(i,n),recs[i]["y"]) for i in allidx)/len(allidx)))
print()
print("=== 条件化：上期6肖中/没中 → 下期押 N 肖 ===")
cond={}
for n in [9,10,11]:
    for nm,S in [("A上期中",A),("B上期没中",B)]:
        o=0;nn=0
        for i in S:
            t=i+1
            if t>=N: continue
            nn+=1
            if recs[t]["te"] in set(cold_n(t,n)): o+=1
        cond[(n,nm)]=(o,nn)
        print("  %2d肖 %s  %d/%d = %5.2f%%" % (n,nm,o,nn,o/nn*100))
print()
print("=== 11肖 分年（单押）===")
yr=defaultdict(lambda:[0,0])
for i in allidx:
    if recs[i]["te"] in set(cold_n(i,11)):
        yr[recs[i]["y"]][1]+=1
    yr[recs[i]["y"]][0]+=1
for y in sorted(yr):
    t,c=yr[y]; print("  %d %d/%d = %5.2f%%" % (y,c,t,c/t*100))
print()
print("=== 11肖 连败 ===")
hit=[1 if recs[i]["te"] in set(cold_n(i,11)) else 0 for i in allidx]
mx=0;cur=0;dist=Counter()
for v in hit:
    if not v: cur+=1
    else:
        if cur: dist[cur]+=1
        cur=0
    mx=max(mx,cur)
if cur: dist[cur]+=1
print("  最长连败 %d 期  分布 %s" % (mx,dict(sorted(dist.items()))))
print()
print("=== 赔率门槛（押 44 号）===")
p=3.49
n11=solo[11][2]
for odds in [46,47,48,49]:
    be=44/odds*100
    print("  赔率 1:%d（含本金）→ 打平需 %.2f%%  实测 %.2f%%  余量 %+.2f" % (odds,be,n11,n11-be))
print()
print("=== 11肖 最近 12 期 ===")
for i in allidx[-12:]:
    g=cold_n(i,11)
    print("  %s期 %s  11肖[%s] 不押[%s] → 特%s%s %s" % (recs[i]["p"],recs[i]["d"]," ".join(g),
          " ".join([x for x in ALL if x not in g]),recs[i]["te"],recs[i]["num"],
          "中" if recs[i]["te"] in set(g) else "未中"))
json.dump({"solo":{str(k):v for k,v in solo.items()},
           "cond":{("%d|%s"%k):v for k,v in cond.items()},
           "yr":{str(k):v for k,v in yr.items()},
           "maxlose":mx,"dist":dict(sorted(dist.items()))}, open("add2.json","w"))
