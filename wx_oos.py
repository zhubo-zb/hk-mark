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
recs=json.load(open("wx_recs.json")); n=len(recs)
BASE=["鼠","牛","虎","兔","龙","猪"]
BMY={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
def bs(r):
    s=set(BASE); s.add(BMY[int(r["year"])]); return s
def two(sets,idx=None):
    rng=range(0,n-1,2) if idx is None else idx
    return sum(1 for i in rng if recs[i]["te"] in sets[i] or recs[i+1]["te"] in sets[i+1])/len(list(rng))*100

# ===== 1. 关系选择做样本外：2020-2023 挑，2024-2026 验 =====
tr=[i for i in range(0,n-1,2) if int(recs[i]["year"])<=2023]
te=[i for i in range(0,n-1,2) if int(recs[i]["year"])>=2024]
print("=== 关系法的样本外（2020-23 选 / 2024-26 验）===")
best=None
for rank in ["比和","生我","我生","我克","克我"]:
    sets=[]
    for r in recs:
        s=set(bs(r))
        for sx in ALL:
            if rel(r["g5"],SX5[sx])==rank: s.add(sx)
        sets.append(s)
    a=two(sets,tr); b=two(sets,te)
    print(f"  加「{rank}」肖  2020-23 {a:5.2f}%   2024-26 {b:5.2f}%")
    if best is None or a>best[1]: best=(rank,a,b)
print(f"→ 用 2020-23 选中「{best[0]}」，它 2024-26 实际 {best[2]:.2f}%")

# ===== 2. 与条件补肖结合 =====
# 基准组按 k 阶梯补肖（第1期空才补），补肖顺序可换成五行优先
ORDER=["马","猴","羊","鸡","狗","蛇","猪","牛","龙","鼠","虎","兔"]
def patch_sets(k, mode="fixed"):
    """返回 (第1期用组, 第2期用组)，第1期空时第2期补k个"""
    s1=[bs(r) for r in recs]
    s2=[]
    for i,r in enumerate(recs):
        if i%2==1:   # 第2期
            prev=s1[i-1]; pre_te=recs[i-1]["te"]
            s=set(s1[i])
            if pre_te not in prev:
                pool=[x for x in ORDER if x not in s]
                if mode=="wx":
                    # 优先补日干「生我」肖，其次「比和」「我生」，再按固定序
                    def key(x):
                        rr=rel(r["g5"],SX5[x])
                        return {"生我":0,"比和":1,"我生":2,"我克":3,"克我":4}[rr]
                    pool.sort(key=key)
                s.update(pool[:k])
            s2.append(s)
        else:
            s2.append(set(s1[i]))
    return s1,s2
print("\n=== 条件补肖（第1期空才补第2期）===")
for k in range(0,6):
    for mode in ("fixed","wx"):
        s1,s2=patch_sets(k,mode)
        ok=0
        for i in range(0,n-1,2):
            if recs[i]["te"] in s1[i] or recs[i+1]["te"] in s2[i+1]: ok+=1
        av=sum(len(s1[i]) if i%2==0 else len(s2[i]) for i in range(n))/n
        tg=sum(len(s1[i]) if i%2==0 else len(s2[i]) for i in range(0,n-1,2))/ (n//2*2)
        print(f"  k={k} {mode:5s} 两期 {ok/(n//2)*100:5.2f}%  均肖 {av:5.2f}")
