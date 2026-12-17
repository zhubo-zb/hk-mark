# -*- coding: utf-8 -*-
import json
from math import comb
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ORDER=["马","猴","羊","鸡","狗","蛇","猪","牛","龙","鼠","虎","兔"]
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
seq=[dict(y=int(r["year"]), te=r["numberList"][6]["shengXiao"],
          all7=[x["shengXiao"] for x in r["numberList"]],
          plains=[x["shengXiao"] for x in r["numberList"][:6]]) for r in ao]
N=len(seq)
def grp(y,k):
    bm=BM[y]; return set(([bm]+[x for x in ORDER if x!=bm])[:k])

print(f"{N} 期\n")
print("=== 六肖（6肖，含本命肖补满）在不同“中”的定义下 ===")
for k in [6,7,8,9,10]:
    a=sum(1 for s in seq if s["te"] in grp(s["y"],k))          # 中特
    b=sum(1 for s in seq if any(x in grp(s["y"],k) for x in s["plains"]))  # 6平码中任一
    c=sum(1 for s in seq if any(x in grp(s["y"],k) for x in s["all7"]))     # 7球中任一
    d=sum(1 for s in seq if s["te"] in grp(s["y"],k) or any(x in grp(s["y"],k) for x in s["plains"]))
    n=k*4-1 if k<12 else 49
    print(f"  {k:2d}肖({n:2d}号)  中特 {a/N*100:5.2f}%  |  平码中任一 {b/N*100:5.2f}%  |  7球中任一 {c/N*100:5.2f}%  |  特或平码 {d/N*100:5.2f}%")

print("\n=== 6 肖在所有口径下的表现（2448 期）===")
k=6
g=[grp(s["y"],k) for s in seq]
hit_te=sum(1 for i,s in enumerate(seq) if s["te"] in g[i])
hit_plain=sum(1 for i,s in enumerate(seq) if any(x in g[i] for x in s["plains"]))
hit_any=sum(1 for i,s in enumerate(seq) if any(x in g[i] for x in s["all7"]))
g2=len(seq)//2
hit_two=sum(1 for i in range(g2) if seq[2*i]["te"] in g[2*i] or seq[2*i+1]["te"] in g[2*i+1])
print(f"  中特            {hit_te}/{N} = {hit_te/N*100:.2f}%   理论 {25/49*100:.2f}%")
print(f"  6 个平码中任一   {hit_plain}/{N} = {hit_plain/N*100:.2f}%")
print(f"  7 个球中任一     {hit_any}/{N} = {hit_any/N*100:.2f}%   理论 {(1-comb(24,7)/comb(49,7))*100:.2f}%")
print(f"  两期至少中一期   {hit_two}/{g2} = {hit_two/g2*100:.2f}%")

print("\n=== 要中特到 80%，需要多少肖 ===")
for k in range(9,13):
    n=k*4-1 if k<12 else 49
    p=n/49*100
    a=sum(1 for s in seq if s["te"] in grp(s["y"],k))
    print(f"  {k:2d}肖({n}号)  实测 {a/N*100:5.2f}%  理论 {p:5.2f}%")

print("\n=== 要中特到 80%，需要多少码（不分肖，直接买号）===")
for n in [37,38,39,40,41]:
    a=sum(1 for i in range(N) if seq[i] is not None)
    # 固定买 1..n
    cnt=0
    for r in ao:
        if int(r["numberList"][6]["number"])<=n: cnt+=1
    print(f"  {n} 码  实测 {cnt/N*100:5.2f}%  理论 {n/49*100:5.2f}%")
