# -*- coding: utf-8 -*-
import json, random
from collections import Counter, defaultdict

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
def cls(n):
    lo = n<=24
    odd = n%2==1
    return (0 if lo else 2) + (1 if odd else 0)  # 0低偶 1低奇 2高偶 3高奇
def sx(n,d):
    CNY={2020:"2020-01-25",2021:"2021-02-12",2022:"2022-02-01",2023:"2023-01-22",2024:"2024-02-10",2025:"2025-01-29",2026:"2026-02-17"}
    y=int(d[:4]); yy=y if d>=CNY[y] else y-1
    Z=["马","蛇","龙","兔","虎","牛","鼠","猪","狗","鸡","猴","羊"]
    return Z[((n-1)%12+(2026-yy)%12)%12]
def nums_of(s,y): return [n for n in range(1,50) if sx(n,f"{y}-06-01")==s]

lastseen={n:-99 for n in range(1,50)}
tmpl=Counter(); diffs=Counter(); tprev=None
res={k:[] for k in ["LOT","DLT","MND","RND","SX","LOT25","DLT25","MND25","SX25"]}
for t in range(N):
    if t>=201:
        r=recs[t]; te=r["te"]; y=r["y"]
        # --- LOT 13码
        T,tn=tmpl.most_common(1)[0]
        quotas=[13*T[i]/7 for i in range(4)]
        base=[int(q) for q in quotas]; rem=13-sum(base)
        order=sorted(range(4),key=lambda i:-(quotas[i]-base[i]))
        for i in order[:rem]: base[i]+=1
        byc={c:[] for c in range(4)}
        for n in range(1,50): byc[cls(n)].append(n)
        lot=[]
        for c in range(4):
            cand=sorted(byc[c],key=lambda n:(lastseen[n],n))
            lot+=cand[:base[c]]
        lot=sorted(lot[:13])
        # --- DLT 13码
        t0=recs[t-1]["te"]
        dl=[t0]
        tops=[d for d,_ in diffs.most_common(12)]
        i=0
        while len(dl)<13 and tops:
            d=tops[i%len(tops)]
            for cand in ((t0+d-1)%49+1,(t0-d-1)%49+1):
                if cand not in dl: dl.append(cand)
                if len(dl)>=13: break
            i+=1
            if i>60: break
        dl=sorted(dl[:13])
        # --- MND 均匀13
        mnd=sorted({round(1+k*48/12) for k in range(13)})
        while len(mnd)<13:
            for n in range(1,50):
                if n not in mnd: mnd.append(n); break
            mnd=sorted(mnd[:13])
        # --- RND
        rnd=sorted(random.Random(t*7919+13).sample(range(1,50),13))
        # --- SX 25 / 三肖13
        b=BM[y]; c=Counter(sx(recs[i]["te"],recs[i]["d"]) for i in range(max(0,t-10),t))
        o=sorted(ALL,key=lambda x:(c[x],IX[x]))
        g=[x for x in o if x!=b][:6]
        if b not in g: g=g[:5]+[b]
        s25=sorted(sum([nums_of(s,y) for s in g],[]))
        s13=sorted(sum([nums_of(s,y) for s in g[-3:]],[]))
        # --- 六肖25内用公式筛13
        q25=sorted({round(1+k*24/12) for k in range(13)})
        # LOT25: 25码内按模板配额选
        lot25=[]
        for c4 in range(4):
            cand=[n for n in s25 if cls(n)==c4]
            cand.sort(key=lambda n:(lastseen[n],n))
            lot25+=cand[:base[c4]]
        lot25=sorted(lot25)
        if len(lot25)<13:
            rest=[n for n in s25 if n not in lot25]; rest.sort(key=lambda n:(lastseen[n],n))
            lot25=sorted(lot25+rest[:13-len(lot25)])
        # DLT25: 25码内与上期特码差在top delta
        dl25=[n for n in s25 if n==t0 or min(abs(n-t0),49-abs(n-t0)) in tops]
        if len(dl25)<13:
            rest=[n for n in s25 if n not in dl25]; rest.sort(key=lambda n:(lastseen[n],n))
            dl25=sorted(dl25+rest[:13-len(dl25)])
        dl25=sorted(dl25[:13])
        # MND25: 25码内均匀取13
        m25=[]
        step=len(s25)/13
        for k in range(13):
            m25.append(s25[min(len(s25)-1,int(round(k*step)))])
        m25=sorted(set(m25))
        if len(m25)<13:
            rest=[n for n in s25 if n not in m25]
            m25=sorted(m25+rest[:13-len(m25)])
        res["LOT"].append(te in lot); res["DLT"].append(te in dl); res["MND"].append(te in mnd)
        res["RND"].append(te in rnd); res["SX"].append(te in s13); res["SX25"].append(te in s25)
        res["LOT25"].append(te in lot25); res["DLT25"].append(te in dl25); res["MND25"].append(te in m25)
    # 更新状态
    r=recs[t]
    for n in r["seven"]: lastseen[n]=t
    tmpl[tuple(Counter(cls(n) for n in r["seven"])[c] for c in range(4))]+=1
    if tprev is not None:
        dd=abs(r["te"]-tprev); dd=min(dd,49-dd)
        if dd>0: diffs[dd]+=1
    tprev=r["te"]
out={}
for k,v in res.items():
    n=len(v); h=sum(v); out[k]=dict(n=n,hit=h,rate=h/n*100)
json.dump(out,open("f3_res.json","w"),ensure_ascii=False,indent=1)
for k,v in out.items(): print(f"{k:6s} {v['hit']}/{v['n']} = {v['rate']:.2f}%")
