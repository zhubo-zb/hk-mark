# -*- coding: utf-8 -*-
import json
from collections import Counter
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IX={x:i for i,x in enumerate(ALL)}
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(d=r["lotteryDate"],y=int(r["year"]),te=r["numberList"][6]["shengXiao"]) for r in ao]
N=len(recs)
def cnt10(t):
    c=Counter()
    for r in recs[:t][-10:]: c[r["te"]]+=1
    return c
def cold6(t):
    b=BM[recs[t]["y"]];c=cnt10(t)
    o=sorted(ALL,key=lambda x:(c[x],IX[x]))
    s=[x for x in o if x!=b][:6]
    if b not in s: s=s[:5]+[b]
    return s
def swap(t,g,m,fk=10):
    if m==0: return g
    c=cnt10(t)
    hot=sorted(g,key=lambda x:(-c[x],IX[x]))[:m]
    pool=[x for x in sorted(ALL,key=lambda x:(c[x],IX[x])) if x not in g]
    return [x for x in g if x not in hot]+pool[:m]

print("=== 冷肖6肖 里再换掉最热的 m 个 ===")
print(f"{'m':>3s}{'全部期':>10s}{'上期中了':>10s}{'上期没中':>10s}")
for m in range(0,5):
    a=an=b=bn=c=cn=0
    for t in range(201,N):
        g=swap(t,cold6(t),m)
        hit=recs[t]["te"] in set(g)
        a+=hit; an+=1
        if recs[t-1]["te"] in set(cold6(t-1)): b+=hit; bn+=1
        else: c+=hit; cn+=1
    print(f"{m:>3d}{a/an*100:>9.2f}%{b/bn*100:>9.2f}%{c/cn*100:>9.2f}%")

print("\n=== 换掉最热的 m 个 → 换成什么 ===")
for tag,fk in [("换成最冷(10期)",10),("换成最冷(20期)",20),("换成最冷(5期)",5),("换成最远(环形)",0)]:
    for m in (1,2):
        a=an=0
        for t in range(201,N):
            g=cold6(t)
            if m:
                c=Counter()
                for r in recs[:t][-10:]: c[r["te"]]+=1
                hot=sorted(g,key=lambda x:(-c[x],IX[x]))[:m]
                if fk:
                    cc=Counter()
                    for r in recs[:t][-fk:]: cc[r["te"]]+=1
                    pool=[x for x in sorted(ALL,key=lambda x:(cc[x],IX[x])) if x not in g]
                else:
                    pool=sorted([x for x in ALL if x not in g],key=lambda x:-min(abs(IX[x]-IX[recs[t-1]["te"]]),12-abs(IX[x]-IX[recs[t-1]["te"]])))
                g=[x for x in g if x not in hot]+pool[:m]
            a+=recs[t]["te"] in set(g); an+=1
        print(f"  {tag} 换{m}   {a/an*100:5.2f}%")

print("\n=== 换掉热肖 × 2期 完整方案 ===")
def full(t):
    return swap(t,cold6(t),2)
for k in range(0,4):
    ok=G=0
    for i in range(201,N-1,2):
        G+=1
        A=full(i); B=full(i+1)
        if k>0 and recs[i]["te"] not in set(A):
            c=cnt10(i+1)
            pool=[x for x in sorted(ALL,key=lambda x:(c[x],IX[x])) if x not in B]
            B=B+pool[:k]
        if recs[i]["te"] in set(A) or recs[i+1]["te"] in set(B): ok+=1
    print(f"  换2热 + 补{k}  {ok}/{G} = {ok/G*100:.2f}%")
