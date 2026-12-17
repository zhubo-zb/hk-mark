# -*- coding: utf-8 -*-
import json
from collections import Counter
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IX={x:i for i,x in enumerate(ALL)}
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(d=r["lotteryDate"],y=int(r["year"]),p=int(r["period"]),
           te=r["numberList"][6]["shengXiao"]) for r in ao]
N=len(recs)
def cnt(t,fk=10):
    c=Counter()
    for r in recs[:t][-fk:]: c[r["te"]]+=1
    return c
def cold6(t):
    b=BM[recs[t]["y"]];c=cnt(t)
    o=sorted(ALL,key=lambda x:(c[x],IX[x]))
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    return g
def hot2(t):
    b=BM[recs[t]["y"]];c=cnt(t)
    o=sorted(ALL,key=lambda x:(c[x],IX[x]))
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    hot=sorted(g,key=lambda x:(-c[x],IX[x]))[:2]
    pool=[x for x in o if x not in g]
    return [x for x in g if x not in hot]+pool[:2]
def hot2keep(t):
    """换热2，但本命肖不许被换掉；若本命在hot里，只换另一个最热的"""
    b=BM[recs[t]["y"]];c=cnt(t)
    o=sorted(ALL,key=lambda x:(c[x],IX[x]))
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    hot=[x for x in sorted(g,key=lambda x:(-c[x],IX[x])) if x!=b][:2]
    pool=[x for x in o if x not in g]
    return [x for x in g if x not in hot]+pool[:2]

allidx=list(range(200,N))
print("=== 六肖里有没有本命肖 ===")
for nm,fn in [("冷肖6肖（不换热）",cold6),("换热2·6肖（当前方案）",hot2),("换热2但保本命（新）",hot2keep)]:
    yes=0; o=0; num=0
    for i in allidx:
        g=fn(i); b=BM[recs[i]["y"]]
        has = b in g
        yes += 1 if has else 0
        num += sum(5 if x==b else 4 for x in g)
        if recs[i]["te"] in set(g): o+=1
    print("  %-22s 含本命 %4d/%d = %5.2f%%   均码 %.2f   命中 %d/%d = %5.2f%%"%(
        nm,yes,len(allidx),yes/len(allidx)*100,num/len(allidx),o,len(allidx),o/len(allidx)*100))
print()
print("=== 本命肖在不在，各自命中率（换热2方案）===")
for tag,cond in [("含本命（25号）",True),("不含本命（24号）",False)]:
    o=n=0
    for i in allidx:
        g=hot2(i); b=BM[recs[i]["y"]]
        if (b in g)==cond:
            n+=1
            if recs[i]["te"] in set(g): o+=1
    print("  %-16s %4d/%4d = %5.2f%%"%(tag,o,n,o/n*100))
print()
print("=== 换热2 把本命肖换掉的频次（按年）===")
from collections import defaultdict
yy=defaultdict(lambda:[0,0])
for i in allidx:
    b=BM[recs[i]["y"]]; g=hot2(i)
    yy[recs[i]["y"]][0]+=1
    if b not in g: yy[recs[i]["y"]][1]+=1
for y in sorted(yy):
    t,c=yy[y]; print("  %d 换掉 %3d/%3d = %5.2f%%"%(y,c,t,c/t*100))
