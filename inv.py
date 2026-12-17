# -*- coding: utf-8 -*-
import json
from collections import Counter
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
NMB={y:{s:[n for n in range(1,50) if sx(n,f"{y}-06-01")==s] for s in ALL} for y in range(2020,2027)}
BYC={c:[n for n in range(1,50) if cls(n)==c] for c in range(4)}

lastseen={n:-99 for n in range(1,50)}
f10=Counter(); f30=Counter()
tmpl=Counter(); diffs=Counter()
tprev=None
K=["SX13","LOT13","DLT13","MND13","HOT10","HOT30","COLD13","INV36_LOT","INV36_DLT","INV36_MND","INV13_HOT"]
hit=Counter(); n=0; seq={k:[] for k in K}
for t in range(N):
    if t>=201:
        r=recs[t]; te=r["te"]; y=r["y"]; n+=1
        # 三肖13
        b=BM[y]; c=Counter(sx(recs[i]["te"],recs[i]["d"]) for i in range(max(0,t-10),t))
        o=sorted(ALL,key=lambda x:(c[x],IX[x]))
        g=[x for x in o if x!=b][:6]
        if b not in g: g=g[:5]+[b]
        sx13=sorted(sum([NMB[y][s] for s in g[-3:]],[]))
        # LOT13
        T,tn=tmpl.most_common(1)[0]
        q=[13*T[i]/7 for i in range(4)]; base=[int(x) for x in q]; rem=13-sum(base)
        for i in sorted(range(4),key=lambda i:-(q[i]-base[i]))[:rem]: base[i]+=1
        lot=[]
        for cc in range(4):
            cand=sorted(BYC[cc],key=lambda x:(lastseen[x],x)); lot+=cand[:base[cc]]
        lot=sorted(lot[:13])
        # DLT13
        t0=recs[t-1]["te"]; tops=[d for d,_ in diffs.most_common(12)]
        dl=[t0]; i=0
        while len(dl)<13 and tops:
            d=tops[i%len(tops)]
            for cd in ((t0+d-1)%49+1,(t0-d-1)%49+1):
                if cd not in dl: dl.append(cd)
                if len(dl)>=13: break
            i+=1
            if i>80: break
        dl=sorted(dl[:13])
        mnd=sorted({round(1+k*48/12) for k in range(13)})
        # HOT / COLD
        hot10=sorted(range(1,50),key=lambda x:(-f10[x],lastseen[x]))[:13]
        hot30=sorted(range(1,50),key=lambda x:(-f30[x],lastseen[x]))[:13]
        cold13=sorted(range(1,50),key=lambda x:(lastseen[x],x))[:13]
        # 补集
        inv_lot=sorted(set(range(1,50))-set(lot))
        inv_dl=sorted(set(range(1,50))-set(dl))
        inv_mnd=sorted(set(range(1,50))-set(mnd))
        # 反选：36补集里取最热13
        rest=sorted(set(range(1,50))-set(lot),key=lambda x:(-f10[x],x))[:13]
        pools=dict(SX13=sx13,LOT13=lot,DLT13=dl,MND13=mnd,HOT10=sorted(hot10),HOT30=sorted(hot30),
                   COLD13=sorted(cold13),INV36_LOT=inv_lot,INV36_DLT=inv_dl,INV36_MND=inv_mnd,
                   INV13_HOT=sorted(rest))
        for k in K:
            ok=te in pools[k]; seq[k].append(1 if ok else 0)
            if ok: hit[k]+=1
    r=recs[t]
    for x in r["seven"]:
        lastseen[x]=t; f10[x]+=1; f30[x]+=1
    # 窗口维护用近似：每期重算（数据量小可接受）
    if t>=10:
        for x in recs[t-10]["seven"]: f10[x]-=1
    if t>=30:
        for x in recs[t-30]["seven"]: f30[x]-=1
    tp=tuple(Counter(cls(x) for x in r["seven"])[cc] for cc in range(4)); tmpl[tp]+=1
    if tprev is not None:
        dd=abs(r["te"]-tprev); dd=min(dd,49-dd)
        if dd: diffs[dd]+=1
    tprev=r["te"]
out={}
for k in K:
    out[k]=dict(hit=hit[k],n=n,rate=hit[k]/n*100,err=100-hit[k]/n*100)
json.dump(out,open("inv_res.json","w"),ensure_ascii=False,indent=1)
LBL=dict(SX13="三肖13",LOT13="Codex13",DLT13="Delta13",MND13="Mandel13",HOT10="热号13(近10)",HOT30="热号13(近30)",
         COLD13="最冷13",INV36_LOT="补集36(反Codex)",INV36_DLT="补集36(反Delta)",INV36_MND="补集36(反Mandel)",INV13_HOT="补集内热号13")
for k in K:
    v=out[k]; print(f"{LBL[k]:18s} 码{v['n'] and (13 if '36' not in k else 36):2d} 中{v['hit']:4d} 命中{v['rate']:6.2f}% 错误{v['err']:6.2f}%")
