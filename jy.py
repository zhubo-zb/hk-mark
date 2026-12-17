# -*- coding: utf-8 -*-
import json, datetime as dt
from collections import Counter
from scipy.stats import chi2_contingency, binomtest
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
JIA={"牛","马","羊","鸡","狗","猪"}      # 家（六畜）
YE=set(ALL)-JIA                          # 野
TIAN={"牛","兔","龙","马","猴","猪"}     # 天
DI=set(ALL)-TIAN                         # 地
QIAN={"鼠","牛","虎","兔","龙","蛇"}      # 前
HOU=set(ALL)-QIAN                        # 后
YIN={"鼠","龙","蛇","马","鸡","猪"}       # 阴
YANG=set(ALL)-YIN                        # 阳
GROUPS={"家/野":(JIA,YE),"天/地":(TIAN,DI),"前/后":(QIAN,HOU),"阴/阳":(YIN,YANG)}

ao=json.load(open("ao_all.json")); hk=json.load(open("hk_recs.json"))
aod={}
for r in ao: aod[r["lotteryDate"][:10]]=r["numberList"][6]["shengXiao"]
aos=sorted(ao,key=lambda r:(r["lotteryDate"],int(r["period"])))
aoseq=[(r["lotteryDate"][:10],r["numberList"][6]["shengXiao"]) for r in aos]
hks=sorted(hk,key=lambda r:(r["date"],r["period"]))

print("=== 分类 ===")
for g,(x,y) in GROUPS.items(): print(f"  {g}  {sorted(x)} | {sorted(y)}")

def two(fn,pairs):
    t=[[0,0],[0,0]]
    for a,b in pairs: t[0 if a in fn[0] else 1][0 if b in fn[0] else 1]+=1
    c,p,d,_=chi2_contingency(t)
    return c,p,t

print("\n=== 澳彩自身：上期 → 本期 ===")
P=[(aoseq[i-1][1],aoseq[i][1]) for i in range(1,len(aoseq))]
for g,fn in GROUPS.items():
    c,p,t=two(fn,P)
    a1=(t[0][0]+t[0][1])/len(P); b1=(t[0][0]+t[1][0])/len(P)
    print(f"  {g}  p={p:.4f}  χ²={c:.1f}  上期A后本期A={t[0][0]/sum(t[0]):.3f} 上期B后本期A={t[1][0]/sum(t[1]):.3f}")

print("\n=== 港彩上期 → 澳彩当日 ===")
hd={r["date"]:r["te"] for r in hks}
ov=sorted(set(hd)&set(aod))
P2=[(hd[d],aod[d]) for d in ov]
for g,fn in GROUPS.items():
    c,p,t=two(fn,P2)
    print(f"  {g}  p={p:.4f}  χ²={c:.1f}")
    print(f"      港A→澳A {t[0][0]}/{sum(t[0])}={t[0][0]/sum(t[0])*100:.1f}%   港B→澳A {t[1][0]}/{sum(t[1])}={t[1][0]/sum(t[1])*100:.1f}%")

print("\n=== 港彩某期 → 澳彩次日 ===")
P3=[]
for r in hks:
    d=dt.date.fromisoformat(r["date"]); nd=(d+dt.timedelta(days=1)).isoformat()
    if nd in aod: P3.append((r["te"],aod[nd]))
for g,fn in GROUPS.items():
    c,p,t=two(fn,P3)
    print(f"  {g}  p={p:.4f}  χ²={c:.1f}")

# 家6肖 / 野6肖 / 天6肖 / 地6肖 作为单期方案
print("\n=== 6 肖方案（澳彩 2448 期）===")
for g,(x,y) in GROUPS.items():
    for nm,grp in [("A",x),("B",y)]:
        n=len(aoseq); ok=sum(1 for d,s in aoseq if s in grp)
        g2=len(aoseq)//2
        ok2=sum(1 for i in range(g2) if aoseq[2*i][1] in grp or aoseq[2*i+1][1] in grp)
        print(f"  {g}·{nm} {sorted(grp)}")
        print(f"      单期 {ok/n*100:.2f}%  两期 {ok2/g2*100:.2f}%  理论 {len(grp)/12*100:.2f}% / {(1-(1-len(grp)/12)**2)*100:.2f}%")
