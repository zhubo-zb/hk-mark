# -*- coding: utf-8 -*-
import json, itertools
from collections import Counter, defaultdict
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

R=["比和","生我","我生","我克","克我"]
recs=json.load(open("wx_recs.json"))
n=len(recs)

def pick(r, subset, use="gan"):
    """按日干五行(use=gan)或日支五行(use=zhi)取关系子集覆盖的生肖"""
    d5 = r["g5"] if use=="gan" else r["z5"]
    return set(sx for sx in ALL if rel(d5,SX5[sx]) in subset)

def two_rate(sets):
    """sets: 每期的选肖集合，返回两期至少中一期"""
    ok=0; tot=0
    for i in range(0,n-1,2):
        a,b=sets[i],sets[i+1]
        if recs[i]["te"] in a or recs[i+1]["te"] in b: ok+=1
        tot+=1
    return ok/tot, tot

# 单期率
def one_rate(sets):
    return sum(1 for i,s in enumerate(sets) if recs[i]["te"] in s)/n

res=[]
for k in range(1,6):
    for sub in itertools.combinations(R,k):
        for use in ("gan","zhi"):
            sets=[pick(r,set(sub),use) for r in recs]
            sizes=Counter(len(s) for s in sets)
            avg=sum(len(s) for s in sets)/n
            r1=one_rate(sets); r2,tot=two_rate(sets)
            res.append(dict(rel=sub,use=use,avg=round(avg,2),one=round(r1*100,2),two=round(r2*100,2),
                            sizes=dict(sizes)))
res.sort(key=lambda x:-x["two"])
print("共", len(res), "种\n=== 两期命中率 Top15 ===")
for x in res[:15]:
    print(f"{x['use']:3s} {'+'.join(x['rel']):20s} 均{x['avg']:5.2f}肖 单{x['one']:5.2f}% 两{x['two']:5.2f}%  {x['sizes']}")
print("\n=== 均肖数<=6.5 的里面最高 ===")
for x in [y for y in res if y["avg"]<=6.5][:12]:
    print(f"{x['use']:3s} {'+'.join(x['rel']):20s} 均{x['avg']:5.2f}肖 单{x['one']:5.2f}% 两{x['two']:5.2f}%")
print("\n=== 均肖数 6.0-7.0 ===")
for x in [y for y in res if 6.0<=y["avg"]<=7.0]:
    print(f"{x['use']:3s} {'+'.join(x['rel']):20s} 均{x['avg']:5.2f}肖 单{x['one']:5.2f}% 两{x['two']:5.2f}%")
json.dump(res,open("wx_scan.json","w"),ensure_ascii=False)
print("\n基准: 固定六肖 77.70% / 底组+本命肖 80.39%")
