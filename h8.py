# -*- coding: utf-8 -*-
import json
from collections import Counter, defaultdict
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IX={x:i for i,x in enumerate(ALL)}
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(d=r["lotteryDate"],y=int(r["year"]),p=int(r["period"]),
           te=r["numberList"][6]["shengXiao"],num=r["numberList"][6]["number"]) for r in ao]
N=len(recs)
def cnt(t,fk=10):
    c=Counter()
    for r in recs[:t][-fk:]: c[r["te"]]+=1
    return c
def cold_n(t,n):
    c=cnt(t); return sorted(ALL,key=lambda x:(c[x],IX[x]))[:n]
def hot2(t):
    b=BM[recs[t]["y"]];c=cnt(t)
    o=sorted(ALL,key=lambda x:(c[x],IX[x]))
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    hot=sorted(g,key=lambda x:(-c[x],IX[x]))[:2]
    pool=[x for x in o if x not in g]
    return [x for x in g if x not in hot]+pool[:2]
def numof(g,y):
    bm=BM[y]; return sum(5 if x==bm else 4 for x in g)

groups=[i for i in range(200,N-1,2)]
A=[i for i in groups if recs[i]["te"] in set(hot2(i))]
B=[i for i in groups if recs[i]["te"] not in set(hot2(i))]

rows=[]
for i in B:
    t=i+1
    if t>=N: continue
    g6=hot2(t); c6=cnt(t)
    pool=[x for x in sorted(ALL,key=lambda x:(c6[x],IX[x])) if x not in g6]
    p1=pool[:2]; hotp=[x for x in sorted(ALL,key=lambda x:(-c6[x],IX[x])) if x not in g6][:2]
    te=recs[t]["te"]
    pos = 0 if te in g6 else (1 if te in p1[:1] else (2 if te in p1 else 9))
    hp  = 0 if te in g6 else (1 if te in hotp[:1] else (2 if te in hotp else 9))
    rows.append(dict(i=i,p1p=recs[i]["p"],t=t,p2p=recs[t]["p"],d2=recs[t]["d"],y=recs[t]["y"],
                     te=te,num=recs[t]["num"],g6=g6,add=p1,g8=g6+p1,pos=pos,hot=hotp,hpos=hp,
                     n8=numof(g6+p1,recs[t]["y"])))
T=len(rows); print("B组=%d"%T)
def dist(key,nm):
    c=Counter(r[key] for r in rows); return c
c8=dist("pos",None); ch=dist("hpos",None)
hit=sum(1 for r in rows if r["pos"]!=9); hitH=sum(1 for r in rows if r["hpos"]!=9)
print("\n=== 8肖(补最冷2) 拆解  T=%d ==="%T)
base=c8[0]; a1=c8[1]; a2=c8[2]; no=c8[9]
print("基础6肖本身中  %3d  %.2f%%  理论(B组底组均码%.2f/49)"%(base,base/T*100,sum(numof(r["g6"],r["y"]) for r in rows)/T))
print("补肖1救回      %3d  %.2f%%"%(a1,a1/T*100))
print("补肖2救回      %3d  %.2f%%"%(a2,a2/T*100))
print("8肖合计        %3d  %.2f%%"%(hit,hit/T*100))
print("未中           %3d  %.2f%%"%(no,no/T*100))
print("\n=== 冷热对撞 同样8肖 ===")
print("补最冷2 → %d/%d = %.2f%%"%(hit,T,hit/T*100))
print("补最热2 → %d/%d = %.2f%%"%(hitH,T,hitH/T*100))
print("差 %+.2f"%(hit/T*100-hitH/T*100))
print("\n=== 分年 ===")
yr=defaultdict(lambda:[0,0])
for r in rows:
    yr[r["y"]][0]+=1
    if r["pos"]!=9: yr[r["y"]][1]+=1
for y in sorted(yr):
    t,c=yr[y]; print("  %d %d/%d = %5.2f%%"%(y,c,t,c/t*100))
print("\n=== 连败 ===")
seq=[1 if r["pos"]!=9 else 0 for r in rows]
mx=0;cur=0;dd=Counter();seg=0;seghit=0;lose_seg=0
for v in seq:
    if not v:
        cur+=1; 
    else:
        if cur: dd[cur]+=1; lose_seg+=1
        cur=0
    mx=max(mx,cur)
if cur: dd[cur]+=1; lose_seg+=1
print("  最长连败 %d  分布 %s  连败段 %d"%(mx,dict(sorted(dd.items())),lose_seg))
json.dump(dict(T=T,base=base,a1=a1,a2=a2,no=no,hit=hit,hitH=hitH,
               yr={str(k):v for k,v in yr.items()},mx=mx,dd=dict(sorted(dd.items())),
               rows=[{k:v for k,v in r.items()} for r in rows]),open("h8.json","w"))
