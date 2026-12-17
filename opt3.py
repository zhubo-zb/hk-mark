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
def cold6(t):
    b=BM[recs[t]["y"]];o=o_(t)
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    return g
def hot2(t):
    b=BM[recs[t]["y"]];c=cnt(t);o=o_(t)
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    hot=sorted(g,key=lambda x:(-c[x],IX[x]))[:2]
    pool=[x for x in o if x not in g]
    return [x for x in g if x not in hot]+pool[:2]
def coldn(t,n): return o_(t)[:n]
def addp(t,g,k):
    o=o_(t); pool=[x for x in o if x not in g]; return g+pool[:k]

G26=[i for i in range(200,N-1,2) if recs[i]["y"]==2026]
GALL=list(range(200,N-1,2))

def stat(fa,fb,S):
    seq=[];num=0
    for i in S:
        A=fa(i); B=fb(i,A); a=recs[i]["te"] in set(A); b=recs[i+1]["te"] in set(B)
        seq.append(1 if (a or b) else 0); num+=len(A)+len(B)
    ok=sum(seq);n=len(seq);mx=0;cur=0
    for v in seq:
        if not v: cur+=1
        else: cur=0
        mx=max(mx,cur)
    return ok,n,ok/n*100,n-ok,mx,num/(2*n)

def show(label,fa,fb):
    r=stat(fa,fb,G26); a=stat(fa,fb,GALL)
    print("  %-32s 2026 %3d/%3d=%5.2f%% 未%2d 连%d | 全量 %4d/%4d=%5.2f%% 未%3d 连%d | %.2f码"%(
        label,r[0],r[1],r[2],r[3],r[4],a[0],a[1],a[2],a[3],a[4],r[5]))
    return (label,r,a)

print("=== 先说个之前漏掉的：底组用 cold6（不换热）比 hot2 高 ===")
show("hot2·6肖 + 补4(10肖)",hot2,lambda i,A: addp(i+1,hot2(i+1),4))
show("cold6·6肖 + 补4(10肖)",cold6,lambda i,A: addp(i+1,cold6(i+1),4))
show("cold6·6肖 + 补5(11肖)",cold6,lambda i,A: addp(i+1,cold6(i+1),5))
show("cold6·6肖 + 补6(12肖)",cold6,lambda i,A: addp(i+1,cold6(i+1),6))
print()
print("=== 全程固定肖数（最省最稳那档）===")
for n in [9,10,11,12]:
    show("全程 %d 肖"%n, lambda i,n=n: coldn(i,n), lambda i,A,n=n: coldn(i+1,n))
print()
print("=== 连败加肖：平时 N 肖，一组没中就下一组加 1 肖 ===")
def ladder(base,cap):
    def fb(i,A):
        # 看前一组是否没中
        k=cap
        return None
    return None
# 手动实现：需要状态
def run_ladder(base,cap,label,S):
    seq=[];num=0;boost=0
    for idx,i in enumerate(S):
        na = min(cap, base + boost)
        A = coldn(i, na) if na>6 else cold6(i)
        nb = min(cap, base + boost)
        B = coldn(i+1, nb)
        a=recs[i]["te"] in set(A); b=recs[i+1]["te"] in set(B)
        ok=1 if (a or b) else 0
        seq.append(ok); num+=len(A)+len(B)
        boost = boost+1 if not ok else 0
        boost=min(boost,cap-base)
    okc=sum(seq);n=len(seq);mx=0;cur=0
    for v in seq:
        if not v: cur+=1
        else: cur=0
        mx=max(mx,cur)
    return okc,n,okc/n*100,n-okc,mx,num/(2*n)
for base,cap in [(9,12),(10,12),(9,11),(10,11)]:
    r=run_ladder(base,cap,None,G26); a=run_ladder(base,cap,None,GALL)
    print("  %-32s 2026 %3d/%3d=%5.2f%% 未%2d 连%d | 全量 %4d/%4d=%5.2f%% 未%3d 连%d | %.2f码"%(
        "底%d肖 没中则升到%d"%(base,cap),r[0],r[1],r[2],r[3],r[4],a[0],a[1],a[2],a[3],a[4],r[5]))
print()
print("=== 双期都用10肖 vs 第1期6肖+第2期10肖 ===")
show("第1期6肖(cold) + 第2期10肖",cold6,lambda i,A: coldn(i+1,10))
show("两期都10肖",lambda i: coldn(i,10),lambda i,A: coldn(i+1,10))
show("第1期8肖 + 第2期10肖",lambda i: coldn(i,8),lambda i,A: coldn(i+1,10))
