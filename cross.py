# -*- coding: utf-8 -*-
import json
from collections import Counter, defaultdict
from scipy.stats import chi2_contingency
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
ao=json.load(open("ao_all.json")); hk=json.load(open("hk_recs.json"))
aod={r["lotteryDate"][:10]:{"te":r["numberList"][6]["shengXiao"]} for r in ao}
hkd={r["date"]:r for r in hk}
ov=sorted(set(aod)&set(hkd))
pairs=[(hkd[d]["te"], aod[d]["te"]) for d in ov]
n=len(pairs)
print(f"同日对齐 {n} 对\n")

IDX={s:i for i,s in enumerate(ALL)}
tab=[[0]*12 for _ in range(12)]
for a,b in pairs: tab[IDX[a]][IDX[b]]+=1
c2,p,dof,_=chi2_contingency(tab)
print(f"港彩当日特肖 → 澳彩当日特肖  12×12  χ²={c2:.1f} df={dof} p={p:.3f}")

same=sum(1 for a,b in pairs if a==b)
print(f"同肖        {same}/{n} = {same/n*100:.2f}%  (理论 8.33)")

LIUHE={"鼠":"牛","牛":"鼠","虎":"猪","猪":"虎","兔":"狗","狗":"兔","龙":"鸡","鸡":"龙","蛇":"猴","猴":"蛇","马":"羊","羊":"马"}
LIUCH={"鼠":"马","马":"鼠","牛":"羊","羊":"牛","虎":"猴","猴":"虎","兔":"鸡","鸡":"兔","龙":"狗","狗":"龙","蛇":"猪","猪":"蛇"}
SAN={"鼠":["猴","龙"],"猴":["鼠","龙"],"龙":["鼠","猴"],"蛇":["鸡","牛"],"鸡":["蛇","牛"],"牛":["蛇","鸡"],
     "虎":["马","狗"],"马":["虎","狗"],"狗":["虎","马"],"猪":["兔","羊"],"兔":["猪","羊"],"羊":["猪","兔"]}
def rate(name, fn, k):
    ok=sum(1 for a,b in pairs if b in fn(a))
    print(f"{name:14s} {ok}/{n} = {ok/n*100:5.2f}%  ({k}肖 理论 {k/12*100:.2f})")
rate("六合", lambda a:{LIUHE[a]}, 1)
rate("六冲", lambda a:{LIUCH[a]}, 1)
rate("六合+六冲", lambda a:{LIUHE[a],LIUCH[a]}, 2)
rate("三合", lambda a:set(SAN[a]), 2)
rate("三合+本肖", lambda a:set(SAN[a])|{a}, 3)
rate("环形±1", lambda a:{ALL[(IDX[a]+d)%12] for d in (1,-1)}, 2)
rate("环形±2", lambda a:{ALL[(IDX[a]+d)%12] for d in (1,-1,2,-2)}, 4)
BASE={"鼠","牛","虎","兔","龙","猪"}
rate("底组6肖", lambda a:BASE, 6)
rate("底组+港彩特肖", lambda a:BASE|{a}, 7)

# 港彩上一期 → 澳彩当日
hks=sorted(hk, key=lambda r:(r["date"],r["period"]))
prev={}
for i in range(1,len(hks)): prev[hks[i]["date"]]=hks[i-1]["te"]
pairs2=[(prev[d], aod[d]["te"]) for d in ov if d in prev]
n2=len(pairs2)
print(f"\n港彩上一期特肖 → 澳彩当日  {n2} 对")
same2=sum(1 for a,b in pairs2 if a==b)
print(f"  同肖  {same2}/{n2} = {same2/n2*100:.2f}%")
ok=sum(1 for a,b in pairs2 if b in BASE|{a})
print(f"  底组+锚  {ok}/{n2} = {ok/n2*100:.2f}%  (7肖 理论 58.33)")
