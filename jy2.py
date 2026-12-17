# -*- coding: utf-8 -*-
import json, datetime as dt
from scipy.stats import chi2_contingency
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
WX={"虎":"木","兔":"木","蛇":"火","马":"火","牛":"土","龙":"土","羊":"土","狗":"土","猴":"金","鸡":"金","鼠":"水","猪":"水"}
JIA={"牛","马","羊","鸡","狗","猪"}; YE=set(ALL)-JIA
TIAN={"牛","兔","龙","马","猴","猪"}; DI=set(ALL)-TIAN
ao=json.load(open("ao_all.json")); hk=json.load(open("hk_recs.json"))
aoseq=[(r["lotteryDate"][:10],r["numberList"][6]["shengXiao"]) for r in sorted(ao,key=lambda r:(r["lotteryDate"],int(r["period"])))]
aod={d:s for d,s in aoseq}
hks=sorted(hk,key=lambda r:(r["date"],r["period"]))
hd={r["date"]:r["te"] for r in hks}
ov=sorted(set(hd)&set(aod))
NS=[]
for r in hks:
    d=dt.date.fromisoformat(r["date"]); nd=(d+dt.timedelta(days=1)).isoformat()
    if nd in aod: NS.append((r["te"],aod[nd]))

def kit(pairs,lab):
    a=[WX[x] for x,y in pairs]; b=[WX[y] for x,y in pairs]
    cats=["金","木","水","火","土"]
    t=[[0]*5 for _ in range(5)]
    for i,j in zip(a,b): t[cats.index(i)][cats.index(j)]+=1
    c,p,d,_=chi2_contingency(t)
    print(f"  {lab} 五行 5×5  χ²={c:.1f} df={d} p={p:.4f}")
    # 家野×天地 4 类
    def cat(s):
        return ("家" if s in JIA else "野")+("天" if s in TIAN else "地")
    t4=[[0]*4 for _ in range(4)]
    cc=["家天","家地","野天","野地"]
    for x,y in pairs:
        if cat(x) in cc and cat(y) in cc: t4[cc.index(cat(x))][cc.index(cat(y))]+=1
    c,p,d,_=chi2_contingency(t4)
    print(f"  {lab} 家野×天地 4×4  χ²={c:.1f} df={d} p={p:.4f}")
    print(f"       分布 { {k:sum(1 for x,_ in pairs if cat(x)==k) for k in cc} }")

print("澳彩自身 上期→本期:")
kit([(aoseq[i-1][1],aoseq[i][1]) for i in range(1,len(aoseq))],"A")
print("\n港彩上期 → 澳彩当日:")
kit([(hd[d],aod[d]) for d in ov],"B")
print("\n港彩某期 → 澳彩次日:")
kit(NS,"C")

# 五行肖 6 肖方案（土4肖 + 挑2）
print("\n=== 五行分组 6 肖 ===")
for nm in ["金","木","水","火","土"]:
    g=[s for s in ALL if WX[s]==nm]
    ok=sum(1 for d,s in aoseq if s in g); n=len(aoseq)
    print(f"  {nm}（{len(g)}肖 {sorted(g)}） 单期 {ok/n*100:.2f}%  理论 {len(g)/12*100:.2f}%")
