# -*- coding: utf-8 -*-
import json
from collections import Counter
from datetime import date
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IX={x:i for i,x in enumerate(ALL)}
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(y=int(r["year"]),te=r["numberList"][6]["shengXiao"],
           pl=[x["shengXiao"] for x in r["numberList"][:6]],
           pn=[int(x["number"]) for x in r["numberList"][:6]]) for r in ao]
N=len(recs)
def pick(t,k,rule,freq_k=20):
    hist=recs[:t]; last=recs[t-1]
    if rule=="fixed":
        b=BM[recs[t]["y"]]
        return set(([b]+[x for x in ALL if x!=b])[:k])
    c=Counter(); pc=Counter()
    for r in hist[-freq_k:]:
        c[r["te"]]+=1
        for x in r["pl"]: pc[x]+=1
    if rule=="hot":   order=sorted(ALL,key=lambda x:(-c[x],IX[x]))
    elif rule=="cold":order=sorted(ALL,key=lambda x:(c[x],IX[x]))
    elif rule=="phot":order=sorted(ALL,key=lambda x:(-pc[x],IX[x]))
    elif rule=="pcold":order=sorted(ALL,key=lambda x:(pc[x],IX[x]))
    elif rule=="ringfar":order=sorted(ALL,key=lambda x:-min(abs(IX[x]-IX[last["te"]]),12-abs(IX[x]-IX[last["te"]])))
    elif rule=="ringnear":order=sorted(ALL,key=lambda x:min(abs(IX[x]-IX[last["te"]]),12-abs(IX[x]-IX[last["te"]])))
    # 优先保证本命肖在内
    b=BM[recs[t]["y"]]
    sel=[x for x in order if x!=b][:k]
    if b not in sel: sel=sel[:k-1]+[b]
    return set(sel)

print("=== 同样肖数，走势选谁 vs 固定 ===")
for k in (6,9,10):
    line=[]
    for rule in ("fixed","cold","hot","x"):
        pass
    res={}
    for rule,fk in [("fixed",20),("cold",50),("cold",20),("cold",10),("cold",5),
                    ("hot",50),("hot",20),("hot",10),("hot",5),
                    ("phot",50),("pcold",50),("ringfar",0),("ringnear",0)]:
        ok=0; tot=0
        for t in range(200,N):
            s=pick(t,k,rule,fk)
            tot+=1
            if recs[t]["te"] in s: ok+=1
        res[rule if rule!="cold" else "cold",fk if rule in("cold","hot","phot","pcold") else 0]=ok/tot
    key="cold"
    rows=[]
    for (r,f),v in res.items():
        rows.append((f"{r}({f})" if f else r,v))
    rows.sort(key=lambda x:-x[1])
    print(f"\n--- {k} 肖（{4*k+1 if k<12 else 49} 号）---")
    for nm,v in rows:
        print(f"  {nm:14s} {v*100:6.2f}%")
