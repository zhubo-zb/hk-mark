# -*- coding: utf-8 -*-
import json
from collections import Counter
Z26=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
CNY={2020:'2020-01-25',2021:'2021-02-12',2022:'2022-02-01',2023:'2023-01-22',
     2024:'2024-02-10',2025:'2025-01-29',2026:'2026-02-17',2027:'2027-02-06'}
def zyear(d):
    y=int(d[:4]); c=CNY.get(y)
    return y-1 if (c and d<c) else y
def off(y): return ((2026-y)%12+12)%12
def zod(n,y): return Z26[((n-1)%12+off(y))%12]
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[]
for r in ao:
    nl=r["numberList"]
    recs.append(dict(d=r["lotteryDate"],y=int(r["year"]),p=int(r["period"]),
        sp=int(nl[6]["number"]),sn=[int(x["number"]) for x in nl[:6]]))
for r in recs: r["sz"]=zod(r["sp"],r["y"])
N=len(recs)
red={1,2,7,8,12,13,18,19,23,24,29,30,34,35,40,45,46}
blue={3,4,9,10,14,15,20,25,26,31,36,37,41,42,47,48}
def color(n): return "红" if n in red else ("蓝" if n in blue else "绿")
def seg(n): return (n-1)//7
def tailv(n): return n%10
def build_pool(t):
    hist=recs[:t]
    if len(hist)<12: return list(range(1,50)),[]
    ct=Counter(tailv(r["sp"]) for r in hist[-10:])
    ht=[x for x,_ in sorted(ct.items(),key=lambda kv:(-kv[1],kv[0]))[:3]]
    A=set(n for n in range(1,50) if tailv(n) in ht)
    cc=Counter(color(r["sp"]) for r in hist[-10:])
    hc=max(["红","蓝","绿"],key=lambda c:(cc[c],c))
    B=set(n for n in range(1,50) if color(n)==hc)
    cs=Counter(seg(r["sp"]) for r in hist[-10:])
    hs=[x for x,_ in sorted(cs.items(),key=lambda kv:(-kv[1],kv[0]))[:2]]
    C=set(n for n in range(1,50) if seg(n) in hs)
    vote=Counter()
    for S in (A,B,C):
        for n in S: vote[n]+=1
    ex=sorted(range(1,50),key=lambda n:(-vote[n],n))[:11]
    return [n for n in range(1,50) if n not in set(ex)],ex
# 2026 期起点
i26=next(i for i,r in enumerate(recs) if r["d"]>="2026-02-17")
rows=[]
for t in range(max(12,i26),N):
    pool,_=build_pool(t)
    rows.append((recs[t],recs[t]["sp"] in set(pool)))
n=len(rows); h=sum(1 for _,x in rows if x)
print("2026 复刻池：样本%d 中%d 未中%d 命中率%.2f%% 均码%.1f"%(n,h,n-h,100*h/n,
      sum(len(build_pool(max(12,i))[0]) for i in range(max(12,i26),N))/n))
# 7 尾（上期特码尾 ±3，取7个尾）
hit=0; tot=0
for t in range(max(1,i26),N):
    a=tailv(recs[t-1]["sp"]); tails={(a+k)%10 for k in range(-3,4)}
    tot+=1; hit+= (tailv(recs[t]["sp"]) in tails)
print("2026 7尾(锚尾±3)：样本%d 中%d 命中率%.2f%%"%(tot,hit,100*hit/tot))
# 下一期（334）预测
pool,ex=build_pool(N)
a=tailv(recs[-1]["sp"])
print("上期",recs[-1]["p"],recs[-1]["d"],"特",recs[-1]["sp"],"尾",a)
print("下期334 池38码:",pool)
print("排除11码:",ex)
print("下期7尾:",sorted({(a+k)%10 for k in range(-3,4)}),"对应号码:",[x for x in range(1,50) if tailv(x) in {(a+k)%10 for k in range(-3,4)}])
