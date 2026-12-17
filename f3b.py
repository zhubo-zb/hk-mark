# -*- coding: utf-8 -*-
import json, random
from collections import Counter, deque
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]; IX={x:i for i,x in enumerate(ALL)}
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ao=json.load(open("ao_all.json"))
if 334 not in {int(r["period"]) for r in ao if int(r["year"])==2026}:
    ao.append({"lotteryDate":"2026-11-30","year":"2026","period":334,"ns":"24",
               "numberList":[{"number":x} for x in "14,28,41,20,45,29,24".split(",")]})
ao=sorted(ao,key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(p=int(r["period"]),d=r["lotteryDate"],y=int(r["year"]),te=int(r["ns"]),
           seven=[int(x["number"]) for x in r["numberList"]]) for r in ao]
N=len(recs)
def cls(n): return (0 if n<=24 else 2)+(1 if n%2==1 else 0)
CNY={2020:"2020-01-25",2021:"2021-02-12",2022:"2022-02-01",2023:"2023-01-22",2024:"2024-02-10",2025:"2025-01-29",2026:"2026-02-17"}
Z=["马","蛇","龙","兔","虎","牛","鼠","猪","狗","鸡","猴","羊"]
def sx(n,d):
    y=int(d[:4]); yy=y if d>=CNY[y] else y-1
    return Z[((n-1)%12+(2026-yy)%12)%12]
NMB={}
for y in range(2020,2027):
    NMB[y]={s:[n for n in range(1,50) if sx(n,f"{y}-06-01")==s] for s in ALL}
BYC={c:[n for n in range(1,50) if cls(n)==c] for c in range(4)}

lastseen={n:-99 for n in range(1,50)}
tmplW={w:deque() for w in (30,60,120)}; tmplC={w:Counter() for w in (30,60,120)}
dW={w:deque() for w in (30,60,120)}; dC={w:Counter() for w in (30,60,120)}
tprev=None
KEYS=["LOT30","LOT60","LOT120","DLT30","DLT60","DLT120","DLT16","MND","RND","SX13","VOTE","SX17","SX21","SX25"]
hit={k:0 for k in KEYS}; n=0; seq={k:[] for k in KEYS}

def lot_pool(W,k=13):
    T,tn=tmplC[W].most_common(1)[0]
    q=[k*T[i]/7 for i in range(4)]
    base=[int(x) for x in q]; rem=k-sum(base)
    for i in sorted(range(4),key=lambda i:-(q[i]-base[i]))[:rem]: base[i]+=1
    out=[]
    for c in range(4):
        cand=sorted(BYC[c],key=lambda x:(lastseen[x],x))
        out+=cand[:base[c]]
    return sorted(out[:k])

def dlt_pool(W,k=13,top=12):
    t0=recs_n1
    tops=[d for d,_ in dC[W].most_common(top)]
    out=[t0]; i=0
    while len(out)<k and tops:
        d=tops[i%len(tops)]
        for cand in ((t0+d-1)%49+1,(t0-d-1)%49+1):
            if cand not in out: out.append(cand)
            if len(out)>=k: break
        i+=1
        if i>80: break
    return sorted(out[:k])

for t in range(N):
    if t>=201:
        r=recs[t]; te=r["te"]; y=r["y"]; recs_n1=recs[t-1]["te"]; n+=1
        pools={}
        for W in (30,60,120):
            if tmplC[W]: pools[f"LOT{W}"]=lot_pool(W)
            if dC[W]: pools[f"DLT{W}"]=dlt_pool(W)
        pools["DLT16"]=dlt_pool(60,13,16)
        pools["MND"]=sorted({round(1+k*48/12) for k in range(13)})
        pools["RND"]=sorted(random.Random(t*7919+13).sample(range(1,50),13))
        b=BM[y]; c=Counter(sx(recs[i]["te"],recs[i]["d"]) for i in range(max(0,t-10),t))
        o=sorted(ALL,key=lambda x:(c[x],IX[x]))
        g=[x for x in o if x!=b][:6]
        if b not in g: g=g[:5]+[b]
        pools["SX13"]=sorted(sum([NMB[y][s] for s in g[-3:]],[]))
        pools["SX17"]=sorted(sum([NMB[y][s] for s in g[-4:]],[]))
        pools["SX21"]=sorted(sum([NMB[y][s] for s in g[-5:]],[]))
        pools["SX25"]=sorted(sum([NMB[y][s] for s in g],[]))
        votes=Counter()
        for kk in ("LOT60","DLT60","MND"):
            for x in pools[kk]: votes[x]+=1
        pools["VOTE"]=sorted(sorted(votes,key=lambda x:(-votes[x],x))[:13])
        for k2 in KEYS:
            if k2 in pools:
                ok=te in pools[k2]
                seq[k2].append(1 if ok else 0)
                if ok: hit[k2]+=1
    r=recs[t]
    for x in r["seven"]: lastseen[x]=t
    tp=tuple(Counter(cls(x) for x in r["seven"])[c] for c in range(4))
    for W in (30,60,120):
        tmplW[W].append(tp); tmplC[W][tp]+=1
        if len(tmplW[W])>W: tmplC[W][tmplW[W].popleft()]-=1
    if tprev is not None:
        dd=abs(r["te"]-tprev); dd=min(dd,49-dd)
        if dd:
            for W in (30,60,120):
                dW[W].append(dd); dC[W][dd]+=1
                if len(dW[W])>W: dC[W][dW[W].popleft()]-=1
    tprev=r["te"]

out={}
for k in KEYS:
    out[k]=dict(hit=hit[k],n=n,rate=hit[k]/n*100,err=100-hit[k]/n*100)
json.dump(out,open("f3_res2.json","w"),ensure_ascii=False,indent=1)
json.dump(seq,open("f3_seq.json","w"))
for k in KEYS:
    v=out[k]; print(f"{k:7s} {v['hit']:4d}/{v['n']} 命中{v['rate']:6.2f}%  错误{v['err']:6.2f}%")
