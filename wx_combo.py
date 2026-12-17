# -*- coding: utf-8 -*-
import json
from collections import Counter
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
ORD={"比和":0,"生我":1,"我生":2,"我克":3,"克我":4}

recs=json.load(open("wx_recs.json")); n=len(recs)
BASE=["鼠","牛","虎","兔","龙","猪"]; BM="马"   # 底组 + 2026本命肖
# 本命肖按年份：2026马 2025蛇 2024龙 2023兔 2022虎 2021牛 2020鼠
BMY={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}

def base_set(r):
    s=set(BASE); s.add(BMY[int(r["year"])]); return s

def two(sets):
    ok=sum(1 for i in range(0,n-1,2) if recs[i]["te"] in sets[i] or recs[i+1]["te"] in sets[i+1])
    return ok/(n//2)*100
def one(sets):
    return sum(1 for i,s in enumerate(sets) if recs[i]["te"] in s)/n*100
def avg(sets): return sum(len(s) for s in sets)/n

rows=[]
def add(name,sets):
    rows.append((name,avg(sets),one(sets),two(sets),[len(s) for s in sets]))

# A 基准
add("基准 底组+本命肖", [base_set(r) for r in recs])

# B 基准 + 五行最强关系(比和)的肖，若不在组内则加
def wx_top(r,rank):
    d5=r["g5"]; return [sx for sx in ALL if rel(d5,SX5[sx])==rank]
for rank in ["比和","生我","我生","我克","克我"]:
    sets=[]
    for r in recs:
        s=set(base_set(r))
        for sx in wx_top(r,rank):
            if sx not in s: s.add(sx)
        sets.append(s)
    add(f"基准+日干「{rank}」肖", sets)

# C 基准 每个关系各剔1个 / 每个关系一个肖版本：基准6.27 + 单一肖(五行该关系里挑号码权重最大)
# D 基准 剔除：组内日五行最弱的肖（克我），若组内有则剔
for rank in ["克我","我克","我生","我克+克我"]:
    sets=[]
    for r in recs:
        s=set(base_set(r))
        cand=[sx for sx in s if any(rel(r["g5"],SX5[sx])==x for x in rank.split("+"))]
        if cand: s.discard(sorted(cand,key=lambda x:ALL.index(x))[0])
        sets.append(s)
    add(f"基准剔「{rank}」肖", sets)

# E 五行 7 肖（最佳 4 关系）
for sub in [("我生","我克","克我"),("生我","我生","克我")]:
    sets=[set(sx for sx in ALL if rel(r["z5"],SX5[sx]) in sub) for r in recs]
    add("日支 "+"+".join(sub), sets)
for sub in [("生我","我克","克我"),("比和","生我","我生")]:
    sets=[set(sx for sx in ALL if rel(r["g5"],SX5[sx]) in sub) for r in recs]
    add("日干 "+"+".join(sub), sets)

print(f"{'方案':28s}{'均肖':>6s}{'单期':>8s}{'两期':>8s}")
for a,b,c,d,e in rows:
    print(f"{a:28s}{b:6.2f}{c:7.2f}%{d:7.2f}%")
json.dump(rows,open("wx_combo.json","w"),ensure_ascii=False)
