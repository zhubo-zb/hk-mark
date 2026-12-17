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
def coldn(t,n):
    c=cnt(t); return sorted(ALL,key=lambda x:(c[x],IX[x]))[:n]
def addp(t,g,k):
    c=cnt(t); pool=[x for x in sorted(ALL,key=lambda x:(c[x],IX[x])) if x not in g]
    return g+pool[:k]

G=[i for i in range(200,N-1,2) if recs[i]["y"]==2026]
GALL=list(range(200,N-1,2))

def ev(fa,fb,label):
    res={}
    for tag,S in [("2026",G),("全量",GALL)]:
        ok=0; both=0; nn=0; num=0
        for i in S:
            A=fa(i); B=fb(i,A)
            a=recs[i]["te"] in set(A); b=recs[i+1]["te"] in set(B)
            if a or b: ok+=1
            else: nn+=1
            if a and b: both+=1
            num+=len(A)+len(B)
        res[tag]=(ok,len(S),ok/len(S)*100,nn,num/(2*len(S)))
    o,n,p,nn,av=res["2026"]; o2,n2,p2,nn2,av2=res["全量"]
    print("  %-30s 2026 %3d/%3d=%5.2f%% 未中%2d 均%.2f | 全量 %4d/%4d=%5.2f%% 未中%3d 均%.2f"%(
        label,o,n,p,nn,av,o2,n2,p2,nn2,av2))
    return res

print("=== 2026 年 16 组没中，先看是否成串 ===")
bad=[i for i in G if not(recs[i]["te"] in set(hot2(i)) or recs[i+1]["te"] in set(addp(i+1,hot2(i+1),2)))]
print("  未中组位置:", [recs[i]["p"] for i in bad])
seq=[]
last=None
for i in G:
    b=0 if (recs[i]["te"] in set(hot2(i)) or recs[i+1]["te"] in set(addp(i+1,hot2(i+1),2))) else 1
    seq.append(b)
runs=[];cur=0
for v in seq:
    if v: cur+=1
    else:
        if cur: runs.append(cur)
        cur=0
if cur: runs.append(cur)
print("  连败串长:", runs, " 最长", max(runs) if runs else 0)
print()
print("=== 优化：第1期6肖不同，第2期不同 ===")
ev(hot2, lambda i,A: addp(i+1,hot2(i+1),2), "现状：6肖 + 8肖(补2)")
ev(hot2, lambda i,A: addp(i+1,hot2(i+1),3), "6肖 + 9肖(补3)")
ev(hot2, lambda i,A: coldn(i+1,8), "6肖 + 纯冷8肖")
ev(hot2, lambda i,A: coldn(i+1,9), "6肖 + 纯冷9肖")
ev(hot2, lambda i,A: addp(i+1,cold6(i+1),2), "6肖 + 冷6补2(8肖)")
ev(lambda i: coldn(i,7), lambda i,A: addp(i+1,hot2(i+1),2), "7肖 + 8肖")
ev(lambda i: coldn(i,7), lambda i,A: addp(i+1,cold6(i+1),2), "7肖 + 冷6补2")
ev(hot2, lambda i,A: addp(i+1,hot2(i+1),2) if recs[i]["te"] in set(A) else addp(i+1,hot2(i+1),3),
   "6肖 + 中了8肖/没中9肖")
print()
print("=== 再往上：9肖起步 ===")
ev(lambda i: coldn(i,9), lambda i,A: coldn(i+1,9), "纯冷9肖 + 纯冷9肖")
ev(hot2, lambda i,A: addp(i+1,[x for x in coldn(i+1,9)],2), "6肖 + 11肖")
