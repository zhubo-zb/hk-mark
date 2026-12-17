# -*- coding: utf-8 -*-
import json, datetime as dt, random
import numpy as np
from scipy.stats import chi2_contingency
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IDX={s:i for i,s in enumerate(ALL)}
ao=json.load(open("ao_all.json")); hk=json.load(open("hk_recs.json"))
aod={}
for r in ao:
    aod[dt.date.fromisoformat(r["lotteryDate"][:10])]=r["numberList"][6]["shengXiao"]
hks=sorted(hk,key=lambda r:(r["date"],r["period"]))
P=[]
for i in range(len(hks)-1):
    d=dt.date.fromisoformat(hks[i]["date"]); nd=d+dt.timedelta(days=1)
    if nd in aod:
        P.append(dict(y=d.year, t=hks[i]["teNum"]%10, s=aod[nd]))
print("对", len(P))
def stat(sample):
    t=[[0]*12 for _ in range(10)]
    for p in sample: t[p["t"]][IDX[p["s"]]]+=1
    return chi2_contingency(t)[0]
obs=stat(P)
print(f"实测 χ²={obs:.1f}")
# 置换：同年内随机打乱澳彩肖与港彩尾的配对
ys=[p["y"] for p in P]; ts=[p["t"] for p in P]; ss=[p["s"] for p in P]
rng=random.Random(42); cnt=0; N=2000
base=[dict(y=ys[i],t=ts[i],s=ss[i]) for i in range(len(P))]
for _ in range(N):
    parts={}
    for p in base: parts.setdefault(p["y"],[]).append(p["s"])
    samp=[]
    idx={}
    for p in base:
        y=p["y"]; i=idx.get(y,0); idx[y]=i+1
        samp.append(dict(y=y,t=p["t"],s=parts[y][i]))
    if stat(samp)>=obs: cnt+=1
print(f"同年内置换 p={cnt/N:.3f}  ({cnt}/{N})")

# 9肖规则：排除 牛龙羊
EX={"牛","龙","羊"}
for nm,ex in [("排牛龙羊(9肖)",{"牛","龙","羊"}),("排鼠虎狗猪(8肖)",{"鼠","虎","狗","猪"})]:
    ok=sum(1 for p in P if p["s"] not in ex)
    print(f"{nm}  {ok}/{len(P)} = {ok/len(P)*100:.2f}%  理论 {(12-len(ex))/12*100:.2f}%")
