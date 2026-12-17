import json,statistics
from collections import Counter
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[int(r["ns"]) for r in ao]; N=len(recs)

def pool(sub,w=None):
    allc=Counter(sub)
    seg=sub if w is None else sub[-w:]
    wc=Counter(seg)
    def tailcnt(t): return sum(wc[x] for x in range(t if t else 10, 50 if t else 41, 10))
    order=sorted(range(10),key=lambda t:(-tailcnt(t),t)); tier={t:j for j,t in enumerate(order)}
    return set(sorted(range(1,50),key=lambda x:(tier[x%10],-allc[x],x))[:13])

def stats(hits):
    n=len(hits); h=sum(hits)
    runs=[];cur=0
    for x in hits:
        if x:
            if cur: runs.append(cur)
            cur=0
        else: cur+=1
    tail=cur
    if cur: runs.append(cur)
    idx=[i for i,x in enumerate(hits) if x]
    gaps=[idx[0]+1]+[idx[i]-idx[i-1] for i in range(1,len(idx))]+[n-idx[-1]]
    cc=Counter(runs)
    return dict(n=n,h=h,rate=h/n*100,mx=max(runs),avgrun=statistics.mean(runs),tail=tail,
        med=statistics.median(gaps),gmean=statistics.mean(gaps),gmax=max(gaps),
        p3=sum(1 for g in gaps if g<=3)/len(gaps)*100,
        p10=sum(1 for g in gaps if g>=10)/len(gaps)*100,cc=cc,gaps=gaps,runs=runs)

res={}
for lab,w in [("w120hot",120),("cumhot",None)]:
    hits=[]
    for t in range(201,N):
        p=pool(recs[:t],w); hits.append(1 if recs[t] in p else 0)
    s=stats(hits); res[lab]=s
    print(f"== {lab}  {s['h']}/{s['n']} = {s['rate']:.2f}%  最长连错 {s['mx']}  平均连错 {s['avgrun']:.2f}  当前连错 {s['tail']}")
    print(f"   间隔中位 {s['med']:.0f} 均值 {s['gmean']:.2f} 最长空窗 {s['gmax']} | 3期内中 {s['p3']:.1f}% | 空窗≥10 {s['p10']:.1f}%")
    print("   连错档:", " ".join(f"{k}连×{v}" for k,v in sorted(s['cc'].items())))
    print("   间隔1-8:", [f"{k}:{Counter(s['gaps'])[k]}" for k in range(1,9)])
json.dump({k:{kk:(vv if not isinstance(vv,Counter) else dict(vv)) for kk,vv in v.items()} for k,v in res.items()},open("tail_seq.json","w"),ensure_ascii=False,indent=1)
