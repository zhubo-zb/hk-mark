# -*- coding: utf-8 -*-
import json
from collections import Counter
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IDX={s:i for i,s in enumerate(ALL)}
recs=json.load(open("wx_recs.json")); n=len(recs)
BASE=["鼠","牛","虎","兔","龙","猪"]
BMY={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
def bs(r):
    s=set(BASE); s.add(BMY[int(r["year"])]); return s

LIUHE={"鼠":"牛","牛":"鼠","虎":"猪","猪":"虎","兔":"狗","狗":"兔","龙":"鸡","鸡":"龙","蛇":"猴","猴":"蛇","马":"羊","羊":"马"}
LIUCHONG={"鼠":"马","马":"鼠","牛":"羊","羊":"牛","虎":"猴","猴":"虎","兔":"鸡","鸡":"兔","龙":"狗","狗":"龙","蛇":"猪","猪":"蛇"}
SANHE={"鼠":["猴","龙"],"猴":["鼠","龙"],"龙":["鼠","猴"],
       "蛇":["鸡","牛"],"鸡":["蛇","牛"],"牛":["蛇","鸡"],
       "虎":["马","狗"],"马":["虎","狗"],"狗":["虎","马"],
       "猪":["兔","羊"],"兔":["猪","羊"],"羊":["猪","兔"]}
SIZHENG=set(["鼠","马","兔","鸡"]); SIKU=set(["龙","狗","牛","羊"]); SISHENG=set(["虎","猴","蛇","猪"])

# ---------- A. 环形距离分布 ----------
dist=Counter()
for i in range(0,n-1,2):
    a=IDX[recs[i]["te"]]; b=IDX[recs[i+1]["te"]]
    d=min((a-b)%12,(b-a)%12); dist[d]+=1
tot=n//2
print(f"=== 第1期→第2期 环形距离（{tot} 组）===")
exp={0:1/12,6:1/12}
for d in range(7):
    e=(1 if d in (0,6) else 2)/12
    p=dist[d]/tot
    z=(p-e)/((e*(1-e)/tot)**.5)
    print(f"  跨{d}  {dist[d]:4d}  实测{p*100:5.2f}%  理论{e*100:5.2f}%  z={z:+5.2f}")

# ---------- B. 锚点(第1期特肖)命理圈 ----------
def anchor_sets(te, mode):
    if mode=="liuhe":  return {te, LIUHE[te]}
    if mode=="chong":  return {te, LIUCHONG[te]}
    if mode=="sanhe":  return {te, *SANHE[te]}
    if mode=="lh_ch":   return {te, LIUHE[te], LIUCHONG[te]}
    if mode=="lh_sh":   return {te, LIUHE[te], *SANHE[te]}
    if mode=="lh_sh_ch":return {te, LIUHE[te], LIUCHONG[te], *SANHE[te]}
    if mode=="all6":    return {te, LIUHE[te], LIUCHONG[te], *SANHE[te]}
    if mode=="ring1":   return {ALL[(IDX[te]+d)%12] for d in (0,1,-1)}
    if mode=="ring2":   return {ALL[(IDX[te]+d)%12] for d in (0,1,2,-1,-2)}
    if mode=="ring3":   return {ALL[(IDX[te]+d)%12] for d in (0,1,2,3,-1,-2,-3)}
    if mode=="ring4":   return {ALL[(IDX[te]+d)%12] for d in (0,1,2,3,4,-1,-2,-3,-4)}

print("\n=== 第2期纯用锚点组（第1期开出的特肖为锚）===")
print(f"{'方案':10s}{'均肖':>6s}{'第2期中':>9s}")
res={}
for m in ["liuhe","chong","sanhe","lh_ch","lh_sh","lh_sh_ch","all6","ring1","ring2","ring3","ring4"]:
    hit=0; sz=0
    for i in range(0,n-1,2):
        s2=anchor_sets(recs[i]["te"],m); sz+=len(s2)
        if recs[i+1]["te"] in s2: hit+=1
    res[m]=hit/tot*100
    print(f"{m:10s}{sz/tot:6.2f}{hit/tot*100:8.2f}%")

# ---------- C. 接入：第1期基准7肖，空则第2期用锚点补 ----------
print("\n=== 第1期基准 + 空时第2期锚点补（对比 k=3 五行序 90.93%）===")
def run(mode, base_only=False):
    ok=0; sz=0
    for i in range(0,n-1,2):
        r1,r2=recs[i],recs[i+1]
        s1=set(bs(r1)); s2=set(bs(r2))
        sz+=len(s1)
        if r1["te"] not in s1:
            a=anchor_sets(r1["te"],mode)
            s2 |= a
        sz+=len(s2)
        if r1["te"] in s1 or r2["te"] in s2: ok+=1
    return ok/tot*100, sz/(tot*2)
for m in ["liuhe","chong","sanhe","lh_sh","all6","ring1","ring2","ring3","ring4"]:
    r,a=run(m); print(f"  锚点 {m:9s} {r:6.2f}%  均{a:5.2f}肖")

# 最优：锚点组只补组外部分，按环形距离由近到远补 k 个
print("\n=== 按环形距离由近到远补 k 个（组外） ===")
for k in range(1,6):
    ok=0; sz=0
    for i in range(0,n-1,2):
        r1,r2=recs[i],recs[i+1]
        s1=set(bs(r1)); s2=set(bs(r2))
        if r1["te"] not in s1:
            a=IDX[r1["te"]]
            order=sorted(range(1,12), key=lambda d:min(d,12-d))
            added=0
            for d in order:
                if added>=k: break
                cand=ALL[(a+d)%12]
                alt=ALL[(a-d)%12]
                for x in (cand,alt):
                    if added>=k: break
                    if x not in s2:
                        s2.add(x); added+=1
        if r1["te"] in s1 or r2["te"] in s2: ok+=1
        sz+=len(s1)+len(s2)
    print(f"  k={k}  {ok/tot*100:6.2f}%  均{sz/(tot*2):5.2f}肖")
