# -*- coding: utf-8 -*-
import json
from collections import Counter
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IX={x:i for i,x in enumerate(ALL)}
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(d=r["lotteryDate"],y=int(r["year"]),p=int(r["period"]),te=r["numberList"][6]["shengXiao"]) for r in ao]
N=len(recs)
def cnt(t,fk=10):
    c=Counter()
    for r in recs[:t][-fk:]: c[r["te"]]+=1
    return c
def pick(t):
    """冷肖6肖, 换掉其中最热的2个, 换成未入选最冷的2个"""
    b=BM[recs[t]["y"]]; c=cnt(t)
    o=sorted(ALL,key=lambda x:(c[x],IX[x]))
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    hot=sorted(g,key=lambda x:(-c[x],IX[x]))[:2]
    pool=[x for x in sorted(ALL,key=lambda x:(c[x],IX[x])) if x not in g]
    return [x for x in g if x not in hot]+pool[:2]
def patch(t,g,k=2):
    c=cnt(t)
    pool=[x for x in sorted(ALL,key=lambda x:(c[x],IX[x])) if x not in g]
    return g+pool[:k]

out=[]
for i in range(200,N-1,2):
    A=pick(i); B=pick(i+1)
    h1=recs[i]["te"] in set(A)
    if not h1: B=patch(i+1,B,2)
    h2=recs[i+1]["te"] in set(B)
    out.append(dict(r1=recs[i]["d"],p1=recs[i]["p"],a=A,t1=recs[i]["te"],h1=h1,
                    r2=recs[i+1]["d"],p2=recs[i+1]["p"],b=B,t2=recs[i+1]["te"],h2=h2,
                    ok=h1 or h2,y=recs[i]["y"]))
n=len(out); ok=sum(1 for x in out if x["ok"])
both=sum(1 for x in out if x["h1"] and x["h2"])
o1=sum(1 for x in out if x["h1"] and not x["h2"])
o2=sum(1 for x in out if not x["h1"] and x["h2"])
nn=sum(1 for x in out if not x["h1"] and not x["h2"])
patched=sum(1 for x in out if not x["h1"])
print(f"组 {n}  中 {ok}  未中 {n-ok}  {ok/n*100:.2f}%")
print(f"都中 {both}({both/n*100:.2f}%)  只1 {o1}  只2 {o2}  都不中 {nn}({nn/n*100:.2f}%)")
print(f"补肖次数 {patched}  单期1 {sum(1 for x in out if x['h1'])/n*100:.2f}%  单期2 {sum(1 for x in out if x['h2'])/n*100:.2f}%")
yr={}
for x in out: yr.setdefault(x["y"],[0,0]); yr[x["y"]][0]+=1; yr[x["y"]][1]+=x["ok"]
for y in sorted(yr): print(f"  {y} {yr[y][1]}/{yr[y][0]} = {yr[y][1]/yr[y][0]*100:.2f}%")
cur=0;mx=0
for x in out:
    cur=cur+1 if x["ok"] else 0; mx=max(mx,cur)
print(f"最长连中 {mx}")
nx=pick(N-1)
print(f"下期 {recs[-1]['p']+1} 6肖: {' '.join(nx)}  ({len(nx)}肖)")
print("换成:", nx, " 10期频次:", {k:cnt(N-1)[k] for k in nx})
json.dump(out,open("d83.json","w"),ensure_ascii=False)
json.dump(dict(yr={str(k):v for k,v in yr.items()},nxt=nx,cur=recs[-1]['p'],curd=recs[-1]['d'],
               curte=recs[-1]['te'],mx=mx,both=both,o1=o1,o2=o2,nn=nn,patched=patched,
               s1=sum(1 for x in out if x['h1'])/n,s2=sum(1 for x in out if x['h2'])/n),
          open("d83meta.json","w"),ensure_ascii=False)
