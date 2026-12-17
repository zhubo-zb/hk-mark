# -*- coding: utf-8 -*-
import json, statistics, random
from collections import Counter
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
te=[int(r["ns"]) for r in ao]; N=len(te)
P369=set(v for v in range(1,50) if v%10 in (3,6,9))
P0369=set(v for v in range(1,50) if v%10 in (0,3,6,9))
hits=[1 if te[i] in P369 else 0 for i in range(201,N)]
print(f"B2 尾369 15码全押: {sum(hits)}/{len(hits)} = {sum(hits)/len(hits)*100:.2f}%  每元{sum(hits)/len(hits)*100-15/46*100:+.2f}%")
R=[];cur=0
for x in hits:
    if x:
        if cur: R.append(cur); cur=0
    else: cur+=1
if cur: R.append(cur)
idx=[i for i,x in enumerate(hits) if x]
G=[idx[0]+1]+[idx[i]-idx[i-1] for i in range(1,len(idx))]+[len(hits)-idx[-1]]
print(f"  最长连错 {max(R)} 平均连错 {statistics.mean(R):.2f} 平均间隔 {statistics.mean(G):.2f} 中位 {statistics.median(G)} 3期内中 {sum(1 for g in G if g<=3)/len(G)*100:.1f}%")
print(f"  连错分布 {dict(sorted(Counter(R).items()))}")
# 分块
B=100; segs=[(s,min(s+B,N)) for s in range(201,N,B)]
h=sum(1 for i in range(201,N) if te[i] in P369); print(f"  分块无关（固定15码）: {h}/{N-201} = {h/(N-201)*100:.2f}%")
# 逐年
yr={}
for i in range(201,N):
    y=int(ao[i]["year"]); yr.setdefault(y,[0,0]); yr[y][0]+=hits[i-201]; yr[y][1]+=1
print("  逐年:",{y:f"{v[0]/v[1]*100:.2f}%" for y,v in sorted(yr.items())})
# 0369 全押 19 码
h19=sum(1 for i in range(201,N) if te[i] in P0369)
print(f"B0 0369 19码全押: {h19}/{N-201} = {h19/(N-201)*100:.2f}%  每元{h19/(N-201)*100-19/46*100:+.2f}%")
# 份额滚动自相关
w=365; rates=[]
for i in range(0,N-w,w//2):
    seg=te[i:i+w]
    if len(seg)<w//2: break
    rates.append(sum(1 for x in seg if x%10 in (3,6,9))/len(seg))
print("365期滚动份额:",[f"{r*100:.1f}" for r in rates])
if len(rates)>2:
    x=rates[:-1]; y=rates[1:]
    mx=statistics.mean(x); my=statistics.mean(y)
    num=sum((a-mx)*(b-my) for a,b in zip(x,y))
    den=(sum((a-mx)**2 for a in x)*sum((b-my)**2 for b in y))**0.5
    print(f"  lag-1 自相关 ρ={num/den:+.3f}  (n={len(x)})")
# 尾369 占比的理论 vs 实际
c=sum(1 for x in te if x%10 in (3,6,9))
print(f"尾369 实际占比 {c}/{N} = {c/N*100:.2f}%  占号 15/49 = {15/49*100:.2f}%")
