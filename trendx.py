# -*- coding: utf-8 -*-
import json, math
from collections import Counter
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IX={x:i for i,x in enumerate(ALL)}
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(y=int(r["year"]),te=r["numberList"][6]["shengXiao"]) for r in ao]
N=len(recs)
def base6(t):
    b=BM[recs[t]["y"]]; return [b]+[x for x in ALL if x!=b][:5]
def cold_order(t,fk=10):
    c=Counter()
    for r in recs[:t][-fk:]: c[r["te"]]+=1
    return sorted(ALL,key=lambda x:(c[x],IX[x]))   # 最冷在前
print("=== 固定6肖 换掉 m 个最热 → 换成最冷 ===")
for m in range(0,6):
    ok=n=0
    for t in range(200,N):
        b=BM[recs[t]["y"]]; g=base6(t)
        if m>0:
            co=cold_order(t); ch=Counter()
            for r in recs[:t][-10:]: ch[r["te"]]+=1
            hot=sorted([x for x in g],key=lambda x:(-ch[x],IX[x]))[:m]
            cand=[x for x in co if x not in g][:m]
            g=[x for x in g if x not in hot]+cand
        n+=1
        if recs[t]["te"] in set(g): ok+=1
    print(f"  换 {m} 个   {ok/n*100:5.2f}%")

print("\n=== 冷肖6肖 × 2期 + 第2期补 k 肖 ===")
def pick(t,k,fk=10):
    b=BM[recs[t]["y"]]
    c=Counter()
    for r in recs[:t][-fk:]: c[r["te"]]+=1
    order=sorted(ALL,key=lambda x:(c[x],IX[x]))
    sel=[x for x in order if x!=b][:k]
    if b not in sel: sel=sel[:k-1]+[b]
    return set(sel)
for k in range(0,4):
    ok=G=0
    for i in range(200,N-1,2):
        G+=1
        a=pick(i,6); b=pick(i+1,6)
        if k>0 and recs[i]["te"] not in a:
            c=Counter()
            for r in recs[:i+1][-10:]: c[r["te"]]+=1
            pool=[x for x in sorted(ALL,key=lambda x:(c[x],IX[x])) if x not in b]
            b=b|set(pool[:k])
        if recs[i]["te"] in a or recs[i+1]["te"] in b: ok+=1
    print(f"  补 {k}   {ok/G*100:5.2f}%  ({ok}/{G})")

print("\n=== 10肖冷肖 ×2期 ===")
ok=G=0
for i in range(200,N-1,2):
    G+=1
    if recs[i]["te"] in pick(i,10,50) or recs[i+1]["te"] in pick(i+1,10,50): ok+=1
print(f"  {ok}/{G} = {ok/G*100:.2f}%")
print("\n=== 10肖固定 ×2期 ===")
ok=G=0
for i in range(200,N-1,2):
    G+=1
    b1=BM[recs[i]["y"]]; g1=set(([b1]+[x for x in ALL if x!=b1])[:10])
    b2=BM[recs[i+1]["y"]]; g2=set(([b2]+[x for x in ALL if x!=b2])[:10])
    if recs[i]["te"] in g1 or recs[i+1]["te"] in g2: ok+=1
print(f"  {ok}/{G} = {ok/G*100:.2f}%")
