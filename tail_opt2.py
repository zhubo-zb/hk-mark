# -*- coding: utf-8 -*-
import json
from collections import Counter, deque
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(d=r["lotteryDate"],y=int(r["year"]),te=int(r["ns"])) for r in ao]
N=len(recs)
CNY={2020:"2020-01-25",2021:"2021-02-12",2022:"2022-02-01",2023:"2023-01-22",2024:"2024-02-10",2025:"2025-01-29",2026:"2026-02-17"}
Z=["马","蛇","龙","兔","虎","牛","鼠","猪","狗","鸡","猴","羊"]
def sx(n,d):
    y=int(d[:4]); yy=y if d>=CNY[y] else y-1
    return Z[((n-1)%12+(2026-yy)%12)%12]
NMB={y:{s:[n for n in range(1,50) if sx(n,f"{y}-06-01")==s] for s in ALL} for y in range(2020,2027)}
TR=["cum","w30","w60","w120","w300","miss","mkv"]; IN=["hot","cold","bm"]
hit={(a,b):0 for a in TR for b in IN}
c=Counter(); wq={w:deque(maxlen=w) for w in (30,60,120,300)}
lasttail={t:-99 for t in range(10)}; mkv=Counter(); tprev=None
n=0
for i in range(200,N):
    r=recs[i]; te=r["te"]
    if sum(c.values())>0:
        wcs={w:Counter(wq[w]) for w in (30,60,120,300)}
        def tc(t,w=None):
            src=wcs[w] if w else c
            return sum(src[x] for x in (10,20,30,40)) if t==0 else sum(src[x] for x in range(t,50,10))
        rk={"cum":sorted(range(10),key=lambda t:(-tc(t),t))}
        for w in (30,60,120,300): rk[f"w{w}"]=sorted(range(10),key=lambda t:(-tc(t,w),t))
        rk["miss"]=sorted(range(10),key=lambda t:(lasttail[t],t))
        rk["mkv"]=sorted(range(10),key=lambda t:(-mkv[(tprev,t)],t)) if (tprev is not None and sum(mkv.values())) else rk["cum"]
        bm=set(NMB[r["y"]][BM[r["y"]]])
        for a in TR:
            tier={t:j for j,t in enumerate(rk[a])}
            for b in IN:
                if b=="hot": key=lambda x:(tier[x%10],-c[x],x)
                elif b=="cold": key=lambda x:(tier[x%10],c[x],x)
                else: key=lambda x:(tier[x%10],0 if x in bm else 1,c[x],x)
                p=sorted(sorted(range(1,50),key=key)[:13])
                if te in p: hit[(a,b)]+=1
        n+=1
    c[te]+=1; lasttail[te%10]=i
    for w in (30,60,120,300): wq[w].append(te)
    if tprev is not None: mkv[(tprev,te%10)]+=1
    tprev=te%10
rows=sorted(((v/n*100,a,b,v) for (a,b),v in hit.items()),reverse=True)
for r_,a,b,h in rows: print(f"{a}|{b:5s} {r_:6.2f}% ({h:4d}) 每元{r_-13/46*100:+.2f}%")
# 下期池
def cur():
    te_last=None
    def tc2(t):
        return sum(wq[120][x] for x in (10,20,30,40)) if t==0 else sum(wq[120][x] for x in range(t,50,10))
    rk=sorted(range(10),key=lambda t:(-tc2(t),t)); tier={t:j for j,t in enumerate(rk)}
    return rk,sorted(sorted(range(1,50),key=lambda x:(tier[x%10],-c[x],x))[:13])
print("尾排序",cur()[0],"下期池",cur()[1])
