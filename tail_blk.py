# -*- coding: utf-8 -*-
import json, random, statistics
from collections import Counter
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(y=int(r["year"]),te=int(r["ns"])) for r in ao]
N=len(recs)
def hotpool(sub,w=None):
    seg=sub if w is None else sub[-w:]
    c=Counter(r["te"] for r in seg)
    tc={t:sum(c[x] for x in range(1,50) if x%10==t) for t in range(10)}
    order=sorted(range(10),key=lambda t:(-tc[t],t)); tier={t:j for j,t in enumerate(order)}
    return sorted(sorted(range(1,50),key=lambda x:(tier[x%10],-c[x],x))[:13])
B=100; start=500
seg=[]
for s in range(start,N,B):
    e=min(s+B,N)
    tr=recs[:s]; te=recs[s:e]
    p1=hotpool(tr); p2=hotpool(tr,300)
    h1=sum(1 for r in te if r["te"] in p1); h2=sum(1 for r in te if r["te"] in p2)
    seg.append((s,e,len(te),h1,h2))
tot=sum(x[2] for x in seg); h1=sum(x[3] for x in seg); h2=sum(x[4] for x in seg)
print(f"分块(100期/块, {len(seg)}块) 总{tot}期")
print(f"  cum|hot  {h1}/{tot} = {h1/tot*100:.2f}%")
print(f"  w300|hot {h2}/{tot} = {h2/tot*100:.2f}%")
print("  理论 13/49 = 26.53%")
rnd=[]
for k in range(300):
    rr=random.Random(k*31+7); pools=[set(rr.sample(range(1,50),13)) for _ in range(400)]
    # 用同一分块结构
    h=0;t=0
    for (s,e,m,_,_) in seg:
        p=pools[k%400]
        h+=sum(1 for r in recs[s:e] if r["te"] in p); t+=len(recs[s:e])
    rnd.append(h/t*100)
mu=statistics.mean(rnd); sd=statistics.pstdev(rnd)
print(f"  随机固定池基线 {mu:.2f}% ± {sd:.2f} (n=300)")
for lab,h in [("cum|hot",h1),("w300|hot",h2)]:
    z=(h/tot*100-mu)/sd
    print(f"  {lab} z = {z:+.2f}")
json.dump(dict(tot=tot,h1=h1,h2=h2,r_mu=mu,r_sd=sd),open("tail_blk.json","w"))
