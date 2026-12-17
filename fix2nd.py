# -*- coding: utf-8 -*-
import json
from collections import Counter
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IX={x:i for i,x in enumerate(ALL)}
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(d=r["lotteryDate"],y=int(r["year"]),te=r["numberList"][6]["shengXiao"],
           pl=[x["shengXiao"] for x in r["numberList"][:6]]) for r in ao]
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
    """当前方案：冷肖6肖换热2"""
    b=BM[recs[t]["y"]];c=cnt(t)
    o=sorted(ALL,key=lambda x:(c[x],IX[x]))
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    hot=sorted(g,key=lambda x:(-c[x],IX[x]))[:2]
    pool=[x for x in sorted(ALL,key=lambda x:(c[x],IX[x])) if x not in g]
    return [x for x in g if x not in hot]+pool[:2]
def addpatch(t,g,k):
    c=cnt(t); pool=[x for x in sorted(ALL,key=lambda x:(c[x],IX[x])) if x not in g]
    return g+pool[:k]

# 先复现：第1期中 573 组，第2期命中 277
ok=0;tot=0;base=[]
for i in range(200,N-1,2):
    A=hot2(i)
    if recs[i]["te"] in set(A):
        tot+=1
        if recs[i+1]["te"] in set(hot2(i+1)): ok+=1
        base.append(i)
print(f"第1期中 {tot} 组，第2期（换热2·6肖）中 {ok} = {ok/tot*100:.2f}%\n")

print("=== 第1期中之后，第2期换什么 ===")
def ev(fn,label):
    o=0
    for i in base:
        g=fn(i+1,i)
        if recs[i+1]["te"] in set(g): o+=1
    print(f"  {label:26s} {o}/{tot} = {o/tot*100:5.2f}%")
    return o

ev(lambda t,i: hot2(t),"换热2·6肖（当前）")
ev(lambda t,i: cold6(t),"冷肖不换·6肖")
ev(lambda t,i: addpatch(t,hot2(t),1),"换热2+补1·7肖")
ev(lambda t,i: addpatch(t,hot2(t),2),"换热2+补2·8肖")
ev(lambda t,i: addpatch(t,hot2(t),3),"换热2+补3·9肖")
ev(lambda t,i: addpatch(t,cold6(t),1),"冷肖+补1·7肖")
ev(lambda t,i: cold6(i),"沿用第1期的冷肖组")
ev(lambda t,i: hot2(i),"沿用第1期的换热组")
ev(lambda t,i: [x for x in hot2(t) if x!=recs[i]["te"]],"换热2 剔除上期特肖")
ev(lambda t,i: hot2(t) if recs[i]["te"] not in hot2(t) else cold6(t),"换热2,上期肖再出则用冷肖")
print()
print("=== 按第1期是否含本命肖分组 ===")
for tag,cond in [("第1期含本命肖",True),("第1期不含本命肖",False)]:
    o=n=0
    for i in base:
        b=BM[recs[i]["y"]]
        if (b in hot2(i))==cond:
            n+=1
            if recs[i+1]["te"] in set(hot2(i+1)): o+=1
    print(f"  {tag:16s} {o}/{n} = {o/n*100 if n else 0:5.2f}%")

print("\n=== 完整方案：第1期中后第2期补 k ===")
for k in range(0,4):
    okk=G=0
    for i in range(200,N-1,2):
        G+=1
        A=hot2(i); B=hot2(i+1)
        if k>0: B=addpatch(i+1,B,k)
        if recs[i]["te"] in set(A) or recs[i+1]["te"] in set(B): okk+=1
    av=(6*G + (6*sum(1 for i in range(200,N-1,2) if recs[i]["te"] in set(hot2(i))) + (6+k)*(G-sum(1 for i in range(200,N-1,2) if recs[i]["te"] in set(hot2(i))))))/(2*G)
    print(f"  补{k}  两期中 {okk}/{G} = {okk/G*100:5.2f}%  每期均 {av:.2f} 肖")
