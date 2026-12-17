# -*- coding: utf-8 -*-
import json
from collections import Counter
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IDX={s:i for i,s in enumerate(ALL)}
ZHI2SX={"子":"鼠","丑":"牛","寅":"虎","卯":"兔","辰":"龙","巳":"蛇","午":"马","未":"羊","申":"猴","酉":"鸡","戌":"狗","亥":"猪"}
LIUHE={"鼠":"牛","牛":"鼠","虎":"猪","猪":"虎","兔":"狗","狗":"兔","龙":"鸡","鸡":"龙","蛇":"猴","猴":"蛇","马":"羊","羊":"马"}
LIUCHONG={"鼠":"马","马":"鼠","牛":"羊","羊":"牛","虎":"猴","猴":"虎","兔":"鸡","鸡":"兔","龙":"狗","狗":"龙","蛇":"猪","猪":"蛇"}
LIUHAI={"鼠":"羊","羊":"鼠","牛":"马","马":"牛","虎":"蛇","蛇":"虎","兔":"龙","龙":"兔","猴":"猪","猪":"猴","鸡":"狗","狗":"鸡"}
SANHE={"鼠":["猴","龙"],"猴":["鼠","龙"],"龙":["鼠","猴"],
       "蛇":["鸡","牛"],"鸡":["蛇","牛"],"牛":["蛇","鸡"],
       "虎":["马","狗"],"马":["虎","狗"],"狗":["虎","马"],
       "猪":["兔","羊"],"兔":["猪","羊"],"羊":["猪","兔"]}
recs=json.load(open("wx_recs.json")); n=len(recs)
BASE=["鼠","牛","虎","兔","龙","猪"]
BMY={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
def bs(r):
    s=set(BASE); s.add(BMY[int(r["year"])]); return s
def ak(r): return ZHI2SX[r["z"]]
tot=n//2

# 优先序：三合(2) > 六合(1) > 六冲 > 六害
def daily_order(te):
    return [*SANHE[te], LIUHE[te], LIUCHONG[te], LIUHAI[te], te]

print("=== 补肖优先序对比（k=3，第1期空才补）===")
def run(keyfn,name):
    ok=0; sz=0
    for i in range(0,n-1,2):
        r1,r2=recs[i],recs[i+1]
        s1=set(bs(r1)); s2=set(bs(r2))
        if r1["te"] not in s1:
            order=keyfn(r1,r2)
            pool=[x for x in order if x not in s2]
            s2.update(pool[:3])
        sz+=len(s1)+len(s2)
        if r1["te"] in s1 or r2["te"] in s2: ok+=1
    print(f"  {name:22s} {ok/tot*100:6.2f}%  均{sz/(n-1):5.2f}肖")
    return ok/tot*100

FIX=["马","猴","羊","鸡","狗","蛇","猪","牛","龙","鼠","虎","兔"]
run(lambda r1,r2: FIX, "固定序")
def ring(r1,r2):
    a=IDX[r1["te"]]; return [ALL[(a+d)%12] for d in (0,1,-1,2,-2,3,-3,4,-4,5,-5,6)]
run(ring, "上期特肖环形")
def day(r1,r2):
    return daily_order(ak(r2))
run(day, "第2期当天日支关系肖")
def day1(r1,r2):
    return daily_order(ak(r1))
run(day1, "第1期当天日支关系肖")
# 混合：环形优先，其内按日支关系
def mix(r1,r2):
    a=IDX[r1["te"]]
    rg=[ALL[(a+d)%12] for d in (0,1,-1,2,-2,3,-3,4,-4,5,-5,6)]
    dset=set(daily_order(ak(r2)))
    return [x for x in rg if x in dset]+[x for x in rg if x not in dset]
run(mix, "环形∩日支关系优先")

# 万金油对照：固定序但换不同起始
print("\n=== 固定序换成各种起点（k=3）===")
for sh in range(0,12,2):
    o=FIX[sh:]+FIX[:sh]
    run(lambda r1,r2,o=o: o, "起点"+o[0])

# 日干锚：日干五行同气肖
G5W={"甲":"木","乙":"木","丙":"火","丁":"火","戊":"土","己":"土","庚":"金","辛":"金","壬":"水","癸":"水"}
SX5={"虎":"木","兔":"木","蛇":"火","马":"火","牛":"土","龙":"土","羊":"土","狗":"土","猴":"金","鸡":"金","鼠":"水","猪":"水"}
print("\n=== 日干五行同气肖（单期）===")
h=0; sz=0
for r in recs:
    w=G5W[r["g"]]; g={s for s in ALL if SX5[s]==w}; sz+=len(g)
    if r["te"] in g: h+=1
print(f"  均{sz/n:.2f}肖  单期{h/n*100:.2f}%  理论{sz/n/12*100:.2f}%")
print("\n=== 日支五行同气肖（单期）===")
Z5={"子":"水","丑":"土","寅":"木","卯":"木","辰":"土","巳":"火","午":"火","未":"土","申":"金","酉":"金","戌":"土","亥":"水"}
h=0; sz=0
for r in recs:
    w=Z5[r["z"]]; g={s for s in ALL if SX5[s]==w}; sz+=len(g)
    if r["te"] in g: h+=1
print(f"  均{sz/n:.2f}肖  单期{h/n*100:.2f}%  理论{sz/n/12*100:.2f}%")
