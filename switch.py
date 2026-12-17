# -*- coding: utf-8 -*-
import json
from collections import Counter
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IX={x:i for i,x in enumerate(ALL)}
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(d=r["lotteryDate"],y=int(r["year"]),te=r["numberList"][6]["shengXiao"]) for r in ao]
N=len(recs)
def cold6(t,fk=10):
    b=BM[recs[t]["y"]];c=Counter()
    for r in recs[:t][-fk:]: c[r["te"]]+=1
    o=sorted(ALL,key=lambda x:(c[x],IX[x]))
    s=[x for x in o if x!=b][:6]
    if b not in s: s=s[:5]+[b]
    return s
def cold_order(t,fk=10):
    c=Counter()
    for r in recs[:t][-fk:]: c[r["te"]]+=1
    return sorted(ALL,key=lambda x:(c[x],IX[x]))

print("=== 上期命中后，下期怎么选 ===")
for name in ("基准(不动)","踢掉上期特肖","完全换新(不重叠)","只留2个重叠","只留3个重叠","只留4个重叠"):
    ok=n=0
    for t in range(201,N):
        g=cold6(t); prev=recs[t-1]["te"]; pv=cold6(t-1)
        prevhit = prev in pv
        if prevhit:
            b=BM[recs[t]["y"]]; co=cold_order(t)
            if name=="踢掉上期特肖":
                cand=[x for x in co if x!=prev and x!=b]
                g=[b]+cand[:5]
            elif name=="完全换新(不重叠)":
                cand=[x for x in co if x not in pv]
                g=cand[:6]
                if b not in g: g=g[:5]+[b]
            elif name.startswith("只留"):
                k=int(name[2]); keep=sorted(g,key=lambda x:(-(x in pv),IX[x]))[:k]
                cand=[x for x in co if x not in keep][:6-k]
                g=keep+cand
        n+=1
        if recs[t]["te"] in set(g): ok+=1
    print(f"  {name:18s} {ok/n*100:5.2f}%")

print("\n=== 只看“上期中了”的那些期 ===")
for name in ("基准(不动)","踢掉上期特肖","完全换新(不重叠)","只留3个重叠"):
    ok=n=0
    for t in range(201,N):
        pv=cold6(t-1)
        if recs[t-1]["te"] not in pv: continue
        g=cold6(t); prev=recs[t-1]["te"]
        b=BM[recs[t]["y"]]; co=cold_order(t)
        if name=="踢掉上期特肖":
            cand=[x for x in co if x!=prev and x!=b]; g=[b]+cand[:5]
        elif name=="完全换新(不重叠)":
            cand=[x for x in co if x not in pv]; g=cand[:6]
            if b not in g: g=g[:5]+[b]
        elif name=="只留3个重叠":
            keep=sorted(g,key=lambda x:(-(x in pv),IX[x]))[:3]
            g=keep+[x for x in co if x not in keep][:3]
        n+=1
        if recs[t]["te"] in set(g): ok+=1
    print(f"  {name:18s} {ok}/{n} = {ok/n*100 if n else 0:5.2f}%")

print("\n=== 上期特肖会不会再出（6肖口径）===")
rep=sum(1 for t in range(201,N) if recs[t]["te"]==recs[t-1]["te"])
print(f"  连肖 {rep}/{N-201} = {rep/(N-201)*100:.2f}%  (理论 8.33%)")
