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

allidx=list(range(200,N))
groups=[i for i in range(200,N-1,2)]
A=[i for i in groups if recs[i]["te"] in set(hot2(i))]
B=[i for i in groups if recs[i]["te"] not in set(hot2(i))]

print("=== 单押 N 肖（每期都押，全量 2248）===")
res={}
for n in range(6,13):
    o=0; sm=0
    for i in allidx:
        g=cold_n(i,n); sm+=numof(g,recs[i]["y"])
        if recs[i]["te"] in set(g): o+=1
    avg=sm/len(allidx); v=o/len(allidx)*100
    res[n]=(o,len(allidx),round(v,2),round(avg,2))
    print("  %2d肖  中 %4d/%d = %5.2f%%   均码 %5.2f" % (n,o,len(allidx),v,avg))
print()
print("=== 赔率余量（1:48 盘口，均码按实际）===")
print("   肖数  均码   打平需    实测    余量")
for n in range(6,12):
    o,t,v,avg=res[n]
    be=avg/48*100
    print("  %2d肖  %5.2f  %6.2f%%  %6.2f%%  %+.2f" % (n,avg,be,v,v-be))
print()
print("=== 8肖 条件化 ===")
for nm,S in [("A上期6肖中",A),("B上期6肖没中",B)]:
    o=0;nn=0
    for i in S:
        t=i+1
        if t>=N: continue
        nn+=1
        if recs[t]["te"] in set(cold_n(t,8)): o+=1
    print("  %s  %d/%d = %5.2f%%" % (nm,o,nn,o/nn*100))
print()
print("=== 8肖 分年（单押）===")
yr=defaultdict(lambda:[0,0])
for i in allidx:
    y=recs[i]["y"]; yr[y][0]+=1
    if recs[i]["te"] in set(cold_n(i,8)): yr[y][1]+=1
for y in sorted(yr):
    t,c=yr[y]; print("  %d %d/%d = %5.2f%%" % (y,c,t,c/t*100))
print()
print("=== 8肖 连败 ===")
hit=[1 if recs[i]["te"] in set(cold_n(i,8)) else 0 for i in allidx]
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
print("=== 8肖 最近 12 期 ===")
for i in allidx[-12:]:
    g=cold_n(i,8)
    ex=[x for x in ALL if x not in g]
    print("  %s期 %s  8肖[%s] 未押[%s] → 特%s%s %s" % (recs[i]["p"],recs[i]["d"]," ".join(g),
          " ".join(ex),recs[i]["te"],recs[i]["num"],
          "中" if recs[i]["te"] in set(g) else "未中"))
print()
print("=== 下期 334 期 8肖 ===")
t=N
c=cnt(t)
o=sorted(ALL,key=lambda x:(c[x],IX[x]))
g8=o[:8]; ex=o[8:]
print("  近10期频次:", " ".join("%s%d"%(x,c[x]) for x in o))
print("  8肖:", " ".join(g8), "=", numof(g8,2026), "号")
print("  未押:", " ".join(ex))
json.dump({"res":{str(k):v for k,v in res.items()},"yr":{str(k):v for k,v in yr.items()},
           "g8":g8,"ex":ex,"maxlose":mx,"dist":dict(sorted(dist.items()))}, open("s8.json","w"))
