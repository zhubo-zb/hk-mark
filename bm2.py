# -*- coding: utf-8 -*-
import json
from collections import Counter, defaultdict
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
    b=BM[recs[t]["y"]];c=cnt(t)
    o=sorted(ALL,key=lambda x:(c[x],IX[x]))
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    hot=[x for x in sorted(g,key=lambda x:(-c[x],IX[x])) if x!=b][:2]
    pool=[x for x in o if x not in g]
    return [x for x in g if x not in hot]+pool[:2]
def addp(t,g,k):
    c=cnt(t); pool=[x for x in sorted(ALL,key=lambda x:(c[x],IX[x])) if x not in g]
    return g+pool[:k]

G=list(range(200,N-1,2))
def run(fn,label,k=2):
    ok=0; both=0; only1=0; only2=0; none=0
    hasBM=[[0,0],[0,0]]   # [含本命?][中/总]
    num=0
    for i in G:
        A=fn(i); B=addp(i+1,fn(i+1),k)
        a=recs[i]["te"] in set(A); b=recs[i+1]["te"] in set(B)
        hasbm = BM[recs[i]["y"]] in A
        hasBM[0 if hasbm else 1][1]+=1
        if a or b:
            ok+=1; hasBM[0 if hasbm else 1][0]+=1
        if a and b: both+=1
        elif a: only1+=1
        elif b: only2+=1
        else: none+=1
        num += len(A)+len(B)
    n=len(G)
    print("  %-24s 两期中 %d/%d = %5.2f%%  均码 %.2f"%(label,ok,n,ok/n*100,num/(2*n)))
    print("      含本命组 %d/%d=%.2f%%   不含本命组 %d/%d=%.2f%%"%(
        hasBM[0][0],hasBM[0][1],hasBM[0][0]/hasBM[0][1]*100 if hasBM[0][1] else 0,
        hasBM[1][0],hasBM[1][1],hasBM[1][0]/hasBM[1][1]*100 if hasBM[1][1] else 0))
    print("      都中 %d(%.2f%%) 只中1 %d 只中2 %d 都没 %d"%(both,both/n*100,only1,only2,none))
    return ok

print("=== 86.21%% 那套用的就是「换热2」，26.16%% 含本命 ===")
print()
print("=== 两期方案：第1期6肖 + 第2期补2（8肖），全量 1124 组 ===")
run(hot2,"换热2（86.21% 那个）")
run(hot2keep,"换热2但保本命（新）")
print()
print("=== 同一套，第2期补 1 / 3 对比 ===")
for k in [0,1,2,3]:
    print("  --- 补%d ---"%k)
    run(hot2,"换热2",k)
    run(hot2keep,"保本命",k)
