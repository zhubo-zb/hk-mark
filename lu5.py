# -*- coding: utf-8 -*-
import json, random, statistics
from collections import Counter
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
te=[int(r["ns"]) for r in ao]; N=len(te)
P0=[v for v in range(1,50) if v%10 in (0,3,6,9)]
def pool0(sub):
    c=Counter(sub); return set(sorted(sorted(P0,key=lambda x:(-c[x],x))[:13]))
# 1 逐期
h=sum(1 for i in range(201,N) if te[i] in pool0(te[:i]))
print(f"1 逐期重选 {h}/{N-201} = {h/(N-201)*100:.2f}%")
# 2 分块 100
B=100; segs=[(s,min(s+B,N)) for s in range(500,N,B)]
hh=tt=0
for s,e in segs:
    p=pool0(te[:s]); hh+=sum(1 for r in te[s:e] if r in p); tt+=e-s
print(f"2 每100期换池 {hh}/{tt} = {hh/tt*100:.2f}%")
# 3 固定池 前45%
sp=int(N*0.45); p=pool0(te[:sp])
h3=sum(1 for r in te[sp:] if r in p)
print(f"3 固定池(前45%) {sorted(p)} {h3}/{N-sp} = {h3/(N-sp)*100:.2f}%")
# 4 随机：限定尾0路内随机13码
rnd=[]; rndall=[]
for k in range(400):
    r=random.Random(k*97+11)
    q=set(r.sample(P0,13)); hq=sum(1 for i in range(201,N) if te[i] in q); rnd.append(hq/(N-201)*100)
    q2=set(r.sample(range(1,50),13)); hq2=sum(1 for i in range(201,N) if te[i] in q2); rndall.append(hq2/(N-201)*100)
print(f"4 尾0路内随机13 {statistics.mean(rnd):.2f}% ± {statistics.pstdev(rnd):.2f}")
print(f"5 全49随机13    {statistics.mean(rndall):.2f}% ± {statistics.pstdev(rndall):.2f}")
# 6 分块内随机
rndB=[]
for k in range(400):
    r=random.Random(k*13+5); tot=0;cnt=0
    for s,e in segs:
        q=set(r.sample(P0,13)); tot+=sum(1 for x in te[s:e] if x in q); cnt+=e-s
    rndB.append(tot/cnt*100)
print(f"6 分块·尾0路随机 {statistics.mean(rndB):.2f}% ± {statistics.pstdev(rndB):.2f}")
# 7 前后段
a=[1 if te[i] in pool0(te[:i]) else 0 for i in range(201,N)]
mid=len(a)//2
print(f"7 前段 {sum(a[:mid])/mid*100:.2f}%  后段 {sum(a[mid:])/(len(a)-mid)*100:.2f}%")
# 8 尾0路 vs 其他路的期数分布（按年）
from collections import defaultdict
yrs=defaultdict(lambda:[0,0,0,0])
for r in ao:
    y=int(r["year"]); t=int(r["ns"])%10
    yrs[y][0 if t in (0,3,6,9) else (1 if t in (1,4,7) else 2)]+=1
    yrs[y][3]+=1
print("8 逐年 尾0路占比:")
for y in sorted(yrs):
    v=yrs[y]; print(f"   {y}: {v[0]/v[3]*100:.2f}%  (n={v[3]})")
