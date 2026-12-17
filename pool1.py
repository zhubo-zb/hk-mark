# -*- coding: utf-8 -*-
"""复刻一个 38 码池（三法投票排除 11 码），并回答：号码模型能不能帮选肖。
注意：本项目原版 export_pools.py 不在当前环境，这是按「三法投票排除 11 码」口径复刻的版本。"""
import json
from collections import Counter

Z26=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']   # 2026 马年，n=1 -> 马
CNY={2018:'2018-02-16',2019:'2019-02-05',2020:'2020-01-25',2021:'2021-02-12',
     2022:'2022-02-01',2023:'2023-01-22',2024:'2024-02-10',2025:'2025-01-29',
     2026:'2026-02-17',2027:'2027-02-06'}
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
N=len(recs)
for r in recs: r["sz"]=zod(r["sp"],r["y"])

def color(n):
    # 澳门六合彩波色
    red={1,2,7,8,12,13,18,19,23,24,29,30,34,35,40,45,46}
    blue={3,4,9,10,14,15,20,25,26,31,36,37,41,42,47,48}
    if n in red: return "红"
    if n in blue: return "蓝"
    return "绿"
def seg(n):  # 7 段
    return (n-1)//7

def tailv(n): return n%10

# ---- 三法投票排除 11 码（每期只用 T 期及之前的数据）----
def build_pool(t):
    """返回 (pool38, excluded11)。t = 当期下标，只能用 t-1 及以前。"""
    hist=recs[:t]
    if len(hist)<12:
        return list(range(1,50)), []
    # 法A：近10期特码尾数频次，最热 3 尾的全部号码 -> 排除候选
    ct=Counter(tailv(r["sp"]) for r in hist[-10:])
    hot_tails=[x for x,_ in sorted(ct.items(),key=lambda kv:(-kv[1],kv[0]))[:3]]
    A=set(n for n in range(1,50) if tailv(n) in hot_tails)
    # 法B：近10期特码波色频次，最热 1 波的全部号码
    cc=Counter(color(r["sp"]) for r in hist[-10:])
    hot_color=max(["红","蓝","绿"],key=lambda c:(cc[c],c))
    B=set(n for n in range(1,50) if color(n)==hot_color)
    # 法C：近10期 7 段频次，最热 2 段的全部号码
    cs=Counter(seg(r["sp"]) for r in hist[-10:])
    hot_seg=[x for x,_ in sorted(cs.items(),key=lambda kv:(-kv[1],kv[0]))[:2]]
    C=set(n for n in range(1,50) if seg(n) in hot_seg)
    vote=Counter()
    for S in (A,B,C):
        for n in S: vote[n]+=1
    # 按票数降序，票数相同按号码升序，取前 11
    ex=sorted(range(1,50),key=lambda n:(-vote[n],n))[:11]
    pool=[n for n in range(1,50) if n not in set(ex)]
    return pool,ex

# ---- 统计 ----
rows=[]
for t in range(12,N):
    pool,ex=build_pool(t)
    zs_of={}
    for n in range(1,50):
        z=zod(n,recs[t]["y"])
        zs_of.setdefault(z,[0,0])
        zs_of[z][0]+=1                       # 总码数
        if n in pool: zs_of[z][1]+=1         # 池内码数
    empty=[z for z,(a,b) in zs_of.items() if b==0]
    covered=[z for z,(a,b) in zs_of.items() if b>0]
    rows.append(dict(t=t,hit=recs[t]["sp"] in set(pool),npool=len(pool),
                     empty=sorted(empty),covered=covered,zextra=sorted(empty)==[],
                     hitz=recs[t]["sz"] in set(covered)))
n=len(rows); h=sum(r["hit"] for r in rows)
hz=sum(r["hitz"] for r in rows)
print("样本 %d 期"%n)
print("38 码池命中 %d = %.2f%%（理论 38/49 = 77.55%%）"%(h,h/n*100))
print("覆盖肖数分布：",Counter(len(r["covered"]) for r in rows))
print("被完整排空的肖数分布：",Counter(len(r["empty"]) for r in rows))
print("池内肖集命中：%d = %.2f%%"%(hz,hz/n*100))
json.dump([{k:v for k,v in r.items() if k!="covered"} for r in rows],open("pool1.json","w"),ensure_ascii=False)
