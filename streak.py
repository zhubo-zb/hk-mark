# -*- coding: utf-8 -*-
import json, itertools, math
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
ao=json.load(open("ao_all.json"))
seq=[r["numberList"][6]["shengXiao"] for r in sorted(ao,key=lambda r:(r["lotteryDate"],int(r["period"])))]
n=len(seq); print(f"澳彩 {n} 期 {sorted(ao,key=lambda r:r['lotteryDate'])[0]['lotteryDate'][:10]} ~ {sorted(ao,key=lambda r:r['lotteryDate'])[-1]['lotteryDate'][:10]}")
combos=list(itertools.combinations(ALL,6))
print(f"六肖组合 {len(combos)} 组\n")
best=[]
for c in combos:
    s=set(c); cur=0; mx=0
    for x in seq:
        if x in s: cur+=1; mx=max(mx,cur)
        else: cur=0
    best.append((mx,"".join(c)))
best.sort(reverse=True)
from collections import Counter
d=Counter(m for m,_ in best)
print("每组六肖在全部 2448 期里的最长连续命中：")
for k in range(max(d),4,-1): print(f"  连中 {k} 期：{d[k]} 组")
print(f"\n最长的 8 组：")
for m,c in best[:8]: print(f"  连中 {m} 期  {c}")
print(f"\n平均最长连胜：{sum(m for m,_ in best)/len(best):.2f} 期")
print(f"最短：{min(m for m,_ in best)} 期")

# 固定 6 肖，连续 k 期全中的理论概率
print("\n固定一组 6 肖，连续 k 期全中的概率：")
for k in [5,8,10,12,15,20]:
    p=0.5**k
    # 在 2448 期里大约有多少个起点
    print(f"  {k:2d} 期  {p*100:.6f}%   (1/{1/p:,.0f})   2448 期里约 {2448*p:.2f} 次机会")

# 20 期至少中 17 期的概率
print("\n20 期里至少中 17 期（错 3 期以内）：")
tot=0
for k in range(17,21):
    tot+=math.comb(20,k)
print(f"  {tot}/2^20 = {tot/2**20*100:.4f}%   (1/{2**20/tot:,.0f})")
print("  → 1 万人同时各发 20 期，期望", round(10000*tot/2**20,1), "人做到")
print("\n20 期全中：")
print(f"  {100/2**20:.6f}%   (1/{2**20:,.0f})   → 100 万人里 {1000000/2**20:.2f} 人")
