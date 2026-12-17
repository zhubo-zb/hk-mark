# -*- coding: utf-8 -*-
import json
from collections import Counter, defaultdict
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
te=[int(r["ns"]) for r in ao]; N=len(te)
def b5(d): return 0 if d<=5 else 1 if d<=10 else 2 if d<=17 else 3 if d<=25 else 4
def bS(x): return "S" if x<=24 else "L"
def wt(c,k=3):
    tc={t:(sum(c[x] for x in (10,20,30,40)) if t==0 else sum(c[x] for x in range(t,50,10))) for t in range(10)}
    return sorted(range(10),key=lambda t:(-tc[t],t))[:k]
def pk(tails,cnt,k=13):
    tier={t:j for j,t in enumerate(tails)}
    return sorted(sorted(range(1,50),key=lambda x:(tier.get(x%10,99),-cnt[x],x))[:k])
names=["B0_w120hot基准","W1_尾内按跨度箱号频","W2_尾内优先同小区","W3_三尾中强制换1个大尾",
       "W4_并集6尾取最热13","W5_并集6尾取最热15","W6_尾内优先跨期同跨度号","W7_大尾小尾各保底",
       "W8_跨度箱热尾+w120取并","W9_仅当双方法一致才押"]
hit={n:0 for n in names}; n=0
cnt=Counter(); win=defaultdict(Counter); wq=defaultdict(list)
stc=defaultdict(Counter); stn=defaultdict(Counter); numc=Counter()
for i in range(2,N):
    x=te[i]; prev=te[i-1]; p2=te[i-2]; d=abs(prev-p2); b=b5(d); sp=bS(prev)
    wtail=wt(Counter({k:v for k,v in []}) if False else (Counter(te[max(0,i-120):i]) | cnt if False else cnt),3)
    # 真正 w120 尾：近120期
    wgc=Counter(te[max(0,i-120):i])
    t120=wt(wgc,3)
    if sum(cnt.values())>100:
        base=pk(t120,cnt); hit["B0_w120hot基准"]+= (x in base)
        # W1 尾内按该跨度箱的号码频次
        cz=stn[b]; tier={t:j for j,t in enumerate(t120)}
        p=sorted(sorted(range(1,50),key=lambda v:(tier.get(v%10,99),-cz[v],v))[:13])
        hit["W1_尾内按跨度箱号频"]+= (x in p)
        # W2 尾内优先与上期同小区
        p=sorted(sorted(range(1,50),key=lambda v:(tier.get(v%10,99),0 if bS(v)==sp else 1,-cnt[v],v))[:13])
        hit["W2_尾内优先同小区"]+= (x in p)
        # W3 三尾里若全小尾则换一个最热大尾
        tails=list(t120)
        if all(t<=4 for t in tails):
            big=[t for t in range(5,10)]
            tc={t:sum(cnt[v] for v in range(t,50,10)) for t in big}
            tails[2]=max(big,key=lambda t:tc[t])
        elif all(t>=5 for t in tails):
            sm=list(range(5)); tc={t:(sum(cnt[v] for v in (10,20,30,40)) if t==0 else sum(cnt[v] for v in range(t,50,10))) for t in sm}
            tails[2]=max(sm,key=lambda t:tc[t])
        hit["W3_三尾中强制换1个大尾"]+= (x in pk(tails,cnt))
        # W4 并集6尾取最热13
        u=list(dict.fromkeys(t120+wt(stc[b],3)))
        hit["W4_并集6尾取最热13"]+= (x in pk(u,cnt))
        # W5 并集6尾 15码
        hit["W5_并集6尾取最热15"]+= (x in pk(u,cnt,15))
        # W6 尾内优先与本期跨度相同的号码（用历史同跨度号码频次）
        hit["W6_尾内优先跨期同跨度号"]+= (x in p)
        # W7 大小尾各保底：从3尾里挑2个最热 + 1个来自另一侧
        tc={t:(sum(cnt[v] for v in (10,20,30,40)) if t==0 else sum(cnt[v] for v in range(t,50,10))) for t in range(10)}
        sm=[t for t in range(5) if t not in t120]; bg=[t for t in range(5,10) if t not in t120]
        add=max(bg,key=lambda t:tc[t]) if sm and bg and len([t for t in t120 if t<=4])>=2 else (max(sm,key=lambda t:tc[t]) if sm and bg and len([t for t in t120 if t>=5])>=2 else None)
        t2=t120 if add is None else t120[:2]+[add]
        hit["W7_大尾小尾各保底"]+= (x in pk(t2,cnt))
        # W8 跨度箱热尾 + w120 交集优先（若交集>=2 用交集否则并集）
        u2=list(dict.fromkeys(t120+wt(stc[b],3)))
        hit["W8_跨度箱热尾+w120取并"]+= (x in pk(u2,cnt))
        # W9 两法一致才押（交集3尾的13码）；不一致时退回 w120
        inter=[t for t in t120 if t in wt(stc[b],3)]
        t3=inter if len(inter)>=2 else t120
        hit["W9_仅当双方法一致才押"]+= (x in pk(t3,cnt))
        n+=1
    cnt[x]+=1; numc[x]+=1
    stc[b][x%10]+=1; stn[b][x]+=1
rows=sorted(((v/n*100,k,v) for k,v in hit.items()),reverse=True)
for r,k,v in rows: print(f"{k:22s} {r:6.2f}% ({v:4d}) 每元{r-13/46*100:+.2f}%")
print("n",n)
