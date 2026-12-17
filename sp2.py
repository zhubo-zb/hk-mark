# -*- coding: utf-8 -*-
import json
from collections import Counter, defaultdict
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
te=[int(r["ns"]) for r in ao]; N=len(te)

def b5(d):
    return 0 if d<=5 else 1 if d<=10 else 2 if d<=17 else 3 if d<=25 else 4
def bS(x): return "S" if x<=24 else "L"
def tails_hot(cnt,k=3):
    tc={t:(sum(cnt[x] for x in (10,20,30,40)) if t==0 else sum(cnt[x] for x in range(t,50,10))) for t in range(10)}
    return sorted(range(10),key=lambda t:(-tc[t],t))[:k]

def build(tails, cnt):
    tier={t:j for j,t in enumerate(tails)}
    return set(sorted(range(1,50),key=lambda x:(tier.get(x%10,99),-cnt[x],x))[:13])

names=["R1_跨度箱热尾","R2_跨度箱冷尾","R3_上期大小热尾","R4_尾差热","R5_大小尾偏向",
       "R6_跨度x大小热尾","R7_上期大小+区内热号","R8_跨度箱+同跨度号频","R9_尾差x大小","R10_近10期跨度热尾"]
hit={n:0 for n in names}; n=0
cnt=Counter(); st_cnt=defaultdict(Counter)   # 状态 -> 尾计数
st_num=defaultdict(Counter)                   # 状态 -> 号码计数
d10=Counter()
for i in range(2,N):
    x=te[i]; prev=te[i-1]; p2=te[i-2]
    if sum(cnt.values())>100:
        s_prev=bS(prev); d=abs(prev-p2); b=b5(d)
        st=f"{s_prev}{b}"
        # R1
        c=st_cnt[("b",b)]
        tails=tails_hot(c) if sum(c.values())>0 else tails_hot(cnt)
        if x in build(tails,cnt): hit["R1_跨度箱热尾"]+=1
        # R2
        tc={t:(sum(c[xx] for xx in (10,20,30,40)) if t==0 else sum(c[xx] for xx in range(t,50,10))) for t in range(10)}
        cold=sorted(range(10),key=lambda t:(tc[t],t))[:3]
        if x in build(cold,cnt): hit["R2_跨度箱冷尾"]+=1
        # R3
        c=st_cnt[("s",s_prev)]
        tails=tails_hot(c) if sum(c.values())>0 else tails_hot(cnt)
        if x in build(tails,cnt): hit["R3_上期大小热尾"]+=1
        # R4 尾差
        top=sorted(range(10),key=lambda dd:(-d10[dd],dd))[:3]
        tx=prev%10
        tails=sorted({(tx+dd)%10 for dd in top})
        if x in build(tails,cnt): hit["R4_尾差热"]+=1
        # R5 大小尾偏向（近30期）
        seg=[te[j] for j in range(max(0,i-30),i)]
        small_tail=sum(1 for v in seg if v%10<=4); tot=len(seg)
        cand=[t for t in range(10) if (t<=4)==(small_tail/tot>0.5)]
        cc=Counter({k:v for k,v in cnt.items() if (k%10<=4)==(small_tail/tot>0.5)})
        tails=tails_hot(cc) if sum(cc.values())>0 else tails_hot(cnt)
        if x in build(tails,cnt): hit["R5_大小尾偏向"]+=1
        # R6 跨度x大小
        c=st_cnt[("x",st)]
        tails=tails_hot(c) if sum(c.values())>3 else tails_hot(cnt)
        if x in build(tails,cnt): hit["R6_跨度x大小热尾"]+=1
        # R7 上期大小 + 区内热号
        zone=[v for v in range(1,50) if bS(v)==s_prev]
        cz=Counter({k:v for k,v in cnt.items() if bS(k)==s_prev})
        p=sorted(zone,key=lambda v:(-cz[v],v))[:13]
        if x in p: hit["R7_上期大小+区内热号"]+=1
        # R8 跨度箱 + 同跨度号频（尾内排序换成该箱号码频次）
        cz=st_num[b]
        c=st_cnt[("b",b)]
        tails=tails_hot(c) if sum(c.values())>0 else tails_hot(cnt)
        tier={t:j for j,t in enumerate(tails)}
        p=sorted(sorted(range(1,50),key=lambda v:(tier.get(v%10,99),-cz[v],v))[:13])
        if x in p: hit["R8_跨度箱+同跨度号频"]+=1
        # R9 尾差 x 大小
        c=st_cnt[("ds",(s_prev,(prev%10-x%10)%10))] if False else None
        st2=f"{s_prev}"
        cx=defaultdict(Counter)
        tails=tails_hot(st_cnt[("dd",s_prev)]) if sum(st_cnt[("dd",s_prev)].values())>3 else tails_hot(cnt)
        if x in build(tails,cnt): hit["R9_尾差x大小"]+=1
        # R10 近10期跨度热尾
        seg=[te[j] for j in range(max(0,i-10),i)]
        cc=Counter(seg)
        tails=tails_hot(cc) if sum(cc.values())>0 else tails_hot(cnt)
        if x in build(tails,cnt): hit["R10_近10期跨度热尾"]+=1
        n+=1
    # 更新
    cnt[x]+=1
    d=abs(x-prev); b=b5(d)
    st_cnt[("b",b)][x%10]+=1
    st_cnt[("s",bS(prev))][x%10]+=1
    st_cnt[("x",f"{bS(prev)}{b}")][x%10]+=1
    st_cnt[("dd",bS(prev))][x%10]+=1
    st_num[b][x]+=1
    d10[(x%10-prev%10)%10]+=1
rows=sorted(((v/n*100,k,v) for k,v in hit.items()),reverse=True)
for r,k,v in rows: print(f"{k:24s} {r:6.2f}% ({v:4d}) 每元{r-13/46*100:+.2f}%")
print("n",n)
