# -*- coding: utf-8 -*-
import json, itertools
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
recs=json.load(open("wx_recs.json")); n=len(recs)
BASE=["鼠","牛","虎","兔","龙","猪"]
BMY={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
def bs(r):
    s=set(BASE); s.add(BMY[int(r["year"])]); return s

# 条件分布 P(第2期特肖 | 第1期空)
cond=Counter(); tot=0
for i in range(0,n-1,2):
    if recs[i]["te"] not in bs(recs[i]):
        tot+=1; cond[recs[i+1]["te"]]+=1
print(f"第1期空的组数 {tot} / {n//2}")
print("此时第2期特肖分布:")
for z,c in cond.most_common():
    print(f"  {z} {c:4d}  {c/tot*100:5.2f}%")

# 组外肖的命中：第1期空时，第2期落在组外的哪个肖
print("\n按“该肖是否已在第2期组内”拆:")
inb=out=hin=hout=0
for i in range(0,n-1,2):
    if recs[i]["te"] in bs(recs[i]): continue
    s2=bs(recs[i+1])
    if recs[i+1]["te"] in s2: inb+=1
    else: out+=1
print(f"  组内 {inb}  组外 {out}  合计 {inb+out}")

# 用“条件分布前3”做补肖序
rank=[z for z,_ in cond.most_common()]
ORDER_FIX=["马","猴","羊","鸡","狗","蛇","猪","牛","龙","鼠","虎","兔"]
def build(order,k,cut=None):
    s1=[];s2=[]
    for i in range(0,n-1,2):
        r1,r2=recs[i],recs[i+1]
        a=set(bs(r1)); b=set(bs(r2))
        if r1["te"] not in a:
            pool=[x for x in order if x not in b]
            b.update(pool[:k])
        s1.append(a); s2.append(b)
    return s1,s2
def rate(s1,s2,idx=None):
    rng=list(range(n//2)) if idx is None else idx
    ok=sum(1 for j in rng if recs[2*j]["te"] in s1[j] or recs[2*j+1]["te"] in s2[j])
    return ok/len(rng)*100

print("\n=== 补肖序对比（k=3）===")
for name,order in [("固定序",ORDER_FIX),("条件分布序",rank)]:
    a,b=build(order,3); print(f"  {name:8s} {rate(a,b):5.2f}%  序={''.join(order[:6])}...")

# 穷举所有 3 肖组合作为“高位优先”，其余按固定序 —— 太粗，改为穷举完整 order 的前3
best=[]
for comb in itertools.combinations(ALL,3):
    order=list(comb)+[x for x in ALL if x not in comb]
    a,b=build(order,3); best.append((rate(a,b),comb))
best.sort(reverse=True)
print("\n=== 前3补肖穷举 Top10（C(12,3)=220）===")
for r,c in best[:10]:
    print(f"  {r:5.2f}%  {' '.join(c)}")
print("  最差:", f"{best[-1][0]:.2f}%", " ".join(best[-1][1]))
print(f"  中位: {best[110][0]:.2f}%")

# 样本外：2020-23 挑，2024-26 验
tr=[j for j in range(n//2) if int(recs[2*j]["year"])<=2023]
te=[j for j in range(n//2) if int(recs[2*j]["year"])>=2024]
btr=[]
for comb in itertools.combinations(ALL,3):
    order=list(comb)+[x for x in ALL if x not in comb]
    a,b=build(order,3); btr.append((rate(a,b,tr),comb))
btr.sort(reverse=True)
win=btr[0][1]
order=list(win)+[x for x in ALL if x not in win]
a,b=build(order,3)
print(f"\n=== 样本外 ===")
print(f"  2020-23 最优前3: {' '.join(win)} ({btr[0][0]:.2f}%)  → 2024-26 实际 {rate(a,b,te):.2f}%")
print(f"  全样本最优前3: {' '.join(best[0][1])} ({best[0][0]:.2f}%)  → 2024-26 {rate(*build(list(best[0][1])+[x for x in ALL if x not in best[0][1]],3),te):.2f}%")
print(f"  固定序 2024-26: {rate(*build(ORDER_FIX,3),te):.2f}%")
