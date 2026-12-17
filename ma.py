# -*- coding: utf-8 -*-
"""本命肖（马）该不该排除：含 vs 不含，按本命冷热分组实测"""
import json
from collections import Counter
CNY={2019:'2019-02-05',2020:'2020-01-25',2021:'2021-02-12',2022:'2022-02-01',
     2023:'2023-01-22',2024:'2024-02-10',2025:'2025-01-29',2026:'2026-02-17',2027:'2027-02-06'}
def zy(d):
    y=int(d[:4]); c=CNY.get(y)
    return y-1 if (c and d<c) else y
Z26=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def off(y): return ((2026-y)%12+12)%12
def zod(n,y): return Z26[((n-1)%12+off(y))%12]
BM={2019:'猪',2020:'鼠',2021:'牛',2022:'虎',2023:'兔',2024:'龙',2025:'蛇',2026:'马'}
IX={z:i for i,z in enumerate(['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪'])}
ALL=list(IX)
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(d=r["lotteryDate"],num=int(r["numberList"][6]["number"])) for r in ao]
for r in recs: r["zy"]=zy(r["d"]); r["z"]=zod(r["num"],r["zy"])
N=len(recs)
def fq(t,w):
    c=Counter(r["z"] for r in recs[max(0,t-w):t]); return {z:c[z] for z in ALL}
def numof(g,y):
    b=BM[y]; return sum(5 if z==b else 4 for z in g)
def cold6_keep(t):
    c=fq(t,10); b=BM[recs[t]["zy"]]
    o=sorted(ALL,key=lambda x:(c[x],IX[x]))
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    return g
def coldN_nobm(t):
    c=fq(t,10)
    return sorted(ALL,key=lambda x:(c[x],IX[x]))[:6]     # 纯冷 6，不管本命

for tag,fn in [("含本命（cold6 现状）",cold6_keep),("不含本命（纯冷 6）",coldN_nobm)]:
    ok=0;nc=0.0;n=0
    for t in range(10,N):
        g=fn(t); y=recs[t]["zy"]; ok+=(recs[t]["z"] in set(g)); nc+=numof(g,y); n+=1
    print("  %-22s 命中 %5.2f%%  均码 %5.2f  余量 %+5.3f"%(tag,ok/n*100,nc/n,ok/n*100-nc/n/48*100))

print()
print("=== 按「本命肖近 10 期冷热」分组 ===")
print(" 条件                    期数   含本命中   不含命中   差")
buckets={}
for t in range(10,N):
    y=recs[t]["zy"]; b=BM[y]; c=fq(t,10); cur=recs[t]["z"]
    k = 0 if c[b]==0 else (1 if c[b]==1 else 2)
    d=buckets.setdefault(k,[0,0,0])
    d[0]+=1
    d[1]+= (cur in set(cold6_keep(t)))
    d[2]+= (cur in set(coldN_nobm(t)))
for k in sorted(buckets):
    n,a,bb=buckets[k]
    lab={0:"本命 10 期 0 次",1:"本命 10 期 1 次",2:"本命 10 期 ≥2 次"}[k]
    print(" %-20s %5d   %5.2f%%    %5.2f%%   %+5.2f"%(lab,n,a/n*100,bb/n*100,bb/n*100-a/n*100))

print()
print("=== 只看「本命 10 期 ≥2 次」且「本命不在冷 6 里」时，本命中了吗 ===")
han=0;nn=0
for t in range(10,N):
    y=recs[t]["zy"]; b=BM[y]; c=fq(t,10)
    if c[b]>=2 and b not in set(coldN_nobm(t)):
        nn+=1; han+= (recs[t]["z"]==b)
print("  样本 %d 期，本命开出 %d 期 = %.2f%%（期望 10.20%%）"%(nn,han,han/nn*100 if nn else 0))

print()
print("=== 最近 20 期马（本命）走势 ===")
M=[r for r in recs if r["zy"]==2026]
for r in M[-20:]:
    mark=" ←马" if r["z"]=="马" else ""
    print("  %s 特%02d %s%s"%(r["d"],r["num"],r["z"],mark))
