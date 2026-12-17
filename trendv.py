# -*- coding: utf-8 -*-
import json, random
from collections import Counter
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IX={x:i for i,x in enumerate(ALL)}
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(d=r["lotteryDate"],y=int(r["year"]),te=r["numberList"][6]["shengXiao"],
           pl=[x["shengXiao"] for x in r["numberList"][:6]]) for r in ao]
N=len(recs)
def pick(t,k,rule="cold",fk=10):
    hist=recs[:t]; b=BM[recs[t]["y"]]
    if rule=="fixed": return set(([b]+[x for x in ALL if x!=b])[:k])
    c=Counter()
    for r in hist[-fk:]: c[r["te"]]+=1
    order=sorted(ALL,key=lambda x:(c[x],IX[x])) if rule=="cold" else sorted(ALL,key=lambda x:(-c[x],IX[x]))
    sel=[x for x in order if x!=b][:k]
    if b not in sel: sel=sel[:k-1]+[b]
    return set(sel)

print("=== 6 肖：冷肖10 vs 固定，分年 ===")
print(f"{'年':6s}{'期数':>6s}{'冷肖':>10s}{'固定':>10s}{'差':>8s}")
tot_c=tot_f=tot_n=0
for y in range(2020,2027):
    ids=[i for i in range(200,N) if recs[i]["y"]==y]
    if not ids: continue
    c=f=0
    for i in ids:
        if recs[i]["te"] in pick(i,6,"cold",10): c+=1
        if recs[i]["te"] in pick(i,6,"fixed"): f+=1
    print(f"{y:<6d}{len(ids):>6d}{c/len(ids)*100:>9.2f}%{f/len(ids)*100:>9.2f}%{(c-f)/len(ids)*100:>+7.2f}")
    tot_c+=c; tot_f+=f; tot_n+=len(ids)
print(f"{'合计':6s}{tot_n:>6d}{tot_c/tot_n*100:>9.2f}%{tot_f/tot_n*100:>9.2f}%{(tot_c-tot_f)/tot_n*100:>+7.2f}")

print("\n=== 分半（前半 / 后半）===")
mid=200+(N-200)//2
for nm,rng in [("前半",range(200,mid)),("后半",range(mid,N))]:
    c=f=n=0
    for i in rng:
        n+=1
        if recs[i]["te"] in pick(i,6,"cold",10): c+=1
        if recs[i]["te"] in pick(i,6,"fixed"): f+=1
    print(f"  {nm} {n} 期   冷肖 {c/n*100:.2f}%   固定 {f/n*100:.2f}%   差 {(c-f)/n*100:+.2f}")

print("\n=== 显著性：冷肖10 与固定 的配对差 ===")
d=0; n=0
for i in range(200,N):
    a=recs[i]["te"] in pick(i,6,"cold",10); b=recs[i]["te"] in pick(i,6,"fixed")
    d+=a-b; n+=1
import math
se=math.sqrt(n*(0.5*0.5))/n
print(f"  差 {d/n*100:+.2f} 个点，n={n}，σ≈{se*100:.2f}，z={d/n/se:+.2f}")

print("\n=== 6 肖冷肖 × 2 期 ===")
G=0; ok=0
for i in range(200,N-1,2):
    G+=1
    if recs[i]["te"] in pick(i,6,"cold",10) or recs[i+1]["te"] in pick(i+1,6,"cold",10): ok+=1
print(f"  {ok}/{G} = {ok/G*100:.2f}%")

print("\n=== 10 肖：冷肖 vs 固定，分年 ===")
for y in range(2021,2027):
    ids=[i for i in range(200,N) if recs[i]["y"]==y]
    c=f=0
    for i in ids:
        if recs[i]["te"] in pick(i,10,"cold",50): c+=1
        if recs[i]["te"] in pick(i,10,"fixed"): f+=1
    print(f"  {y} {len(ids):3d}期  冷肖 {c/len(ids)*100:5.2f}%  固定 {f/len(ids)*100:5.2f}%  {(c-f)/len(ids)*100:+.2f}")
