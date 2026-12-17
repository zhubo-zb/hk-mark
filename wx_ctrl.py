# -*- coding: utf-8 -*-
import json, random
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
def base_set(r):
    s=set(BASE); s.add(BMY[int(r["year"])]); return s
def two(sets):
    return sum(1 for i in range(0,n-1,2) if recs[i]["te"] in sets[i] or recs[i+1]["te"] in sets[i+1])/(n//2)*100
def one(sets): return sum(1 for i,s in enumerate(sets) if recs[i]["te"] in s)/n*100
def avg(sets): return sum(len(s) for s in sets)/n

b=[base_set(r) for r in recs]
print(f"基准           均{avg(b):5.2f} 单{one(b):5.2f}% 两{two(b):5.2f}%")

# 目标：基准 + 日干"生我"肖
tgt=[]
for r in recs:
    s=set(base_set(r))
    for sx in ALL:
        if rel(r["g5"],SX5[sx])=="生我": s.add(sx)
    tgt.append(s)
print(f"基准+生我肖     均{avg(tgt):5.2f} 单{one(tgt):5.2f}% 两{two(tgt):5.2f}%")

# 对照：同肖数随机加
random.seed(7)
ks=[len(t)-len(s) for s,t in zip(b,tgt)]
print("每期加肖数分布:", Counter(ks))
rnd=[]
for trial in range(300):
    sets=[]
    for i,r in enumerate(recs):
        s=set(b[i]); pool=[x for x in ALL if x not in s]
        s.update(random.sample(pool,ks[i])); sets.append(s)
    rnd.append(two(sets))
rnd.sort()
m=sum(rnd)/len(rnd); sd=(sum((x-m)**2 for x in rnd)/len(rnd))**.5
print(f"随机加同数       均两期 {m:.2f}%  sd={sd:.2f}  p95={rnd[int(.95*len(rnd))]:.2f}  五行={two(tgt):.2f}%")
print(f"五行 vs 随机 z = {(two(tgt)-m)/sd:+.2f}")

# 分年
print("\n分年（基准 / +生我 / 随机中位）")
for y in range(2020,2027):
    idx=[i for i,r in enumerate(recs) if int(r["year"])==y]
    sub=[i for i in idx if i+1<n and (i%2==0)]
    def tr(sets):
        ok=sum(1 for i in sub if recs[i]["te"] in sets[i] or recs[i+1]["te"] in sets[i+1])
        return ok/len(sub)*100
    print(f"  {y}  基准{tr(b):5.1f}%   生我{tr(tgt):5.1f}%   ({len(sub)}组)")

# 生我肖自身的独立命中率 & 是否已在组内
inb=0; out=0; hin=0; hout=0
for i,r in enumerate(recs):
    for sx in ALL:
        if rel(r["g5"],SX5[sx])=="生我":
            if sx in b[i]:
                inb+=1; hin+= (sx==r["te"])
            else:
                out+=1; hout+= (sx==r["te"])
print(f"\n生我肖：组内 {inb} 次命中{hin} ({hin/inb*100:.2f}%)  组外 {out} 次命中{hout} ({hout/out*100:.2f}%)")
print("（12 肖随机 8.33%；组外肖按号码权重约 8.0%）")
