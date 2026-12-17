# -*- coding: utf-8 -*-
import json
from collections import Counter
from datetime import date
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IX={x:i for i,x in enumerate(ALL)}
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(d=r["lotteryDate"],y=int(r["year"]),p=int(r["period"]),te=r["numberList"][6]["shengXiao"],
           tn=int(r["numberList"][6]["number"])) for r in ao]
N=len(recs)
def pick(t,k,fk=10):
    b=BM[recs[t]["y"]]
    c=Counter()
    for r in recs[:t][-fk:]: c[r["te"]]+=1
    order=sorted(ALL,key=lambda x:(c[x],IX[x]))
    sel=[x for x in order if x!=b][:k]
    if b not in sel: sel=sel[:k-1]+[b]
    return sel
out=[]
for i in range(200,N-1,2):
    a=pick(i,6); b=pick(i+1,6)
    hit1=recs[i]["te"] in a
    patch=0
    if not hit1:
        c=Counter()
        for r in recs[:i+1][-10:]: c[r["te"]]+=1
        pool=[x for x in sorted(ALL,key=lambda x:(c[x],IX[x])) if x not in b]
        if pool: b=b+[pool[0]]; patch=1
    hit2=recs[i+1]["te"] in b
    out.append(dict(r1=recs[i]["d"],p1=recs[i]["p"],a=a,t1=recs[i]["te"],h1=hit1,
                    r2=recs[i+1]["d"],p2=recs[i+1]["p"],b=b,t2=recs[i+1]["te"],h2=hit2,
                    patch=patch,ok=hit1 or hit2,y=recs[i]["y"]))
ok=sum(1 for x in out if x["ok"])
print(f"组数 {len(out)}  中 {ok}  未中 {len(out)-ok}  {ok/len(out)*100:.2f}%  补肖次数 {sum(x['patch'] for x in out)}")
yr={}
for x in out: yr.setdefault(x["y"],[0,0]); yr[x["y"]][0]+=1; yr[x["y"]][1]+=x["ok"]
print("\n分年：")
for y in sorted(yr): print(f"  {y}  {yr[y][1]}/{yr[y][0]} = {yr[y][1]/yr[y][0]*100:.2f}%")
# 连续
cur=0; mx=0
for x in out:
    cur = cur+1 if x["ok"] else 0
    mx=max(mx,cur)
print(f"\n最长连续命中 {mx} 组")
print(f"\n最新期 {recs[-1]['p']}  {recs[-1]['d']}  特 {recs[-1]['te']}")
nxt=pick(N-1,6); print(f"下期 {recs[-1]['p']+1} 推荐6肖: {' '.join(nxt)}")
json.dump(out,open("d82.json","w"),ensure_ascii=False)
json.dump(dict(yr={str(k):v for k,v in yr.items()},nxt=nxt,cur=recs[-1]['p'],curd=recs[-1]['d'],curte=recs[-1]['te'],mx=mx),open("d82meta.json","w"),ensure_ascii=False)
