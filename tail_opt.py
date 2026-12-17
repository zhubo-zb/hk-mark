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

TAILRULE=["cum","w30","w60","w120","w300","miss","mkv"]
INNER=["hot","cold","bm"]
K=len(TAILRULE)*len(INNER)
hit={f"{a}|{b}":0 for a in TAILRULE for b in INNER}
hitA=dict(hit); hitB=dict(hit)
c=Counter(); win={w:deque() for w in (30,60,120,300)}; winC={w:Counter() for w in (30,60,120,300)}
lasttail={t:-99 for t in range(10)}
mkv=Counter(); tprev=None; n=0; nA=0; nB=0
TOT=0
# 预热：窗口必须吃满前 200 期历史，否则 w120/w300 在起步阶段窗口是空的
for i in range(200):
    _t=recs[i]["te"]%10
    c[_t]+=1; lasttail[_t]=i
    for w in (30,60,120,300):
        win[w].append(_t); winC[w][_t]+=1
        if len(win[w])>w: winC[w][win[w].popleft()]-=1
    if tprev is not None: mkv[(tprev,_t)]+=1
    tprev=_t
for i in range(200,N):
    r=recs[i]; te=r["te"]; tail=te%10
    if sum(c.values())>0:
        S=sum(c.values())
        def tcnt(t):
            if t==0: return c[t*10] if t*10>0 else sum(c[x] for x in (10,20,30,40))
            return sum(c[x] for x in range(t,50,10))
        # 各规则下的尾排序
        rk={}
        rk["cum"]=sorted(range(10),key=lambda t:(-tcnt(t),t))
        for w in (30,60,120,300):
            rk[f"w{w}"]=sorted(range(10),key=lambda t:(-sum(winC[w][x] for x in range(t,50,10)),t))
        rk["miss"]=sorted(range(10),key=lambda t:(lasttail[t],t))  # 最久未出优先
        if tprev is not None and sum(mkv.values())>0:
            rk["mkv"]=sorted(range(10),key=lambda t:(-mkv[(tprev,t)],t))
        else:
            rk["mkv"]=rk["cum"]
        bm=set(NMB[r["y"]][BM[r["y"]]])
        mid=(N-200)//2
        bucket = "A" if i-200 < mid else "B"
        for tr in TAILRULE:
            order=rk[tr]; tier={t:j for j,t in enumerate(order)}
            for ir in INNER:
                if ir=="hot":
                    key=lambda x:(tier[x%10],-c[x],x)
                elif ir=="cold":
                    key=lambda x:(tier[x%10],c[x],x)
                else:
                    key=lambda x:(tier[x%10],0 if x in bm else 1,c[x],x)
                pool=sorted(sorted(range(1,50),key=key)[:13])
                k=f"{tr}|{ir}"
                if te in pool:
                    hit[k]+=1
                    if bucket=="A": hitA[k]+=1
                    else: hitB[k]+=1
        n+=1
        if bucket=="A": nA+=1
        else: nB+=1
    c[te]+=1; lasttail[tail]=i
    for w in (30,60,120,300):
        win[w].append(tail); winC[w][tail]+=1
        if len(win[w])>w: winC[w][win[w].popleft()]-=1
    if tprev is not None: mkv[(tprev,tail)]+=1
    tprev=tail
out={"n":n,"nA":nA,"nB":nB,"all":{},"A":{},"B":{}}
rows=[]
for k in hit:
    out["all"][k]=hit[k]/n*100; out["A"][k]=hitA[k]/nA*100; out["B"][k]=hitB[k]/nB*100
    rows.append((hit[k]/n*100,k,hitA[k]/nA*100,hitB[k]/nB*100,hit[k]))
rows.sort(reverse=True)
for r_,k,a,b,h in rows:
    print(f"{k:12s} 全{r_:6.2f}% ({h:4d})  前{a:6.2f}%  后{b:6.2f}%  每元{r_-13/46*100:+.2f}%")
json.dump(out,open("tail_opt.json","w"),ensure_ascii=False,indent=1)
