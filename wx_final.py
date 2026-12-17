# -*- coding: utf-8 -*-
import json
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
W=["木","火","土","金","水"]
SHENG={W[i]:W[(i+1)%5] for i in range(5)}
KE={W[i]:W[(i+2)%5] for i in range(5)}
SX5={"虎":"木","兔":"木","蛇":"火","马":"火","牛":"土","龙":"土","羊":"土","狗":"土","猴":"金","鸡":"金","鼠":"水","猪":"水"}
def rel(d5,s5):
    if d5==s5: return "比和"
    if SHENG[d5]==s5: return "我生"
    if SHENG[s5]==d5: return "生我"
    if KE[d5]==s5: return "我克"
    if KE[s5]==d5: return "克我"
recs=json.load(open("wx_recs.json")); n=len(recs)
BASE=["鼠","牛","虎","兔","龙","猪"]
BMY={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
def bs(r):
    s=set(BASE); s.add(BMY[int(r["year"])]); return s
ORDER=["马","猴","羊","鸡","狗","蛇","猪","牛","龙","鼠","虎","兔"]

def build(k,mode,cut=None):
    """cut: 只用 cut 之前的数据决定补肖序（这里 mx 排序规则固定，故 cut 只影响 k 的选择，略）"""
    s1=[]; s2=[]
    for i,r in enumerate(recs):
        base=bs(r)
        if i%2==0:
            s1.append(set(base)); s2.append(set(base))
        else:
            prev=bs(recs[i-1]); pre=recs[i-1]["te"]
            s=set(base)
            if pre not in prev and k>0:
                pool=[x for x in ORDER if x not in s]
                if mode=="wx":
                    pool.sort(key=lambda x:{"生我":0,"比和":1,"我生":2,"我克":3,"克我":4}[rel(r["g5"],SX5[x])])
                s.update(pool[:k])
            s1.append(set(base)); s2.append(set(s))
    return s1,s2

def stats(s1,s2,idx=None):
    rng=list(range(0,n-1,2)) if idx is None else idx
    ok=sum(1 for i in rng if recs[i]["te"] in s1[i] or recs[i+1]["te"] in s2[i+1])
    av=sum(len(s2[i]) for i in rng)/(len(rng)*2)*2
    tot=sum(len(s1[i])+len(s2[i+1]) for i in rng)/(len(rng)*2)
    return ok/len(rng)*100, tot

print("=== 完整阶梯（两期至少中一期）===")
print(f"{'k':>2s} {'固定序':>8s} {'五行序':>8s} {'均肖':>6s}")
for k in range(0,6):
    a,_=stats(*build(k,"fixed")); b,av=stats(*build(k,"wx"))
    print(f"{k:2d} {a:7.2f}% {b:7.2f}% {av:6.2f}")

print("\n=== k=3 五行序 分年 ===")
s1,s2=build(3,"wx")
for y in range(2020,2027):
    idx=[i for i in range(0,n-1,2) if int(recs[i]["year"])==y]
    r,av=stats(s1,s2,idx)
    print(f"  {y}  {r:5.2f}%  ({len(idx)}组, 均{av:.2f}肖)")

print("\n=== 样本外：2020-23 定 k / 2024-26 验（五行序）===")
tr=[i for i in range(0,n-1,2) if int(recs[i]["year"])<=2023]
te=[i for i in range(0,n-1,2) if int(recs[i]["year"])>=2024]
best=max(range(0,7), key=lambda k: stats(*build(k,"wx"),tr)[0])
print(f"  2020-23 最优 k={best} ({stats(*build(best,'wx'),tr)[0]:.2f}%)  → 2024-26 实际 {stats(*build(best,'wx'),te)[0]:.2f}%")
for k in range(0,6):
    print(f"   k={k}  2020-23 {stats(*build(k,'wx'),tr)[0]:5.2f}%   2024-26 {stats(*build(k,'wx'),te)[0]:5.2f}%")

print("\n=== k=3 五行序 vs 固定序：逐组差异 ===")
a1,a2=build(3,"fixed"); b1,b2=build(3,"wx")
onlyw=onlyf=0
for i in range(0,n-1,2):
    w=(recs[i]["te"] in b1[i] or recs[i+1]["te"] in b2[i+1])
    f=(recs[i]["te"] in a1[i] or recs[i+1]["te"] in a2[i+1])
    if w and not f: onlyw+=1
    if f and not w: onlyf+=1
tot=n//2
import math
z=(onlyw-onlyf)/math.sqrt(onlyw+onlyf) if onlyw+onlyf else 0
print(f"  五行独中 {onlyw} 组 / 固定独中 {onlyf} 组  → 净 +{onlyw-onlyf}，z={z:+.2f}")
