# -*- coding: utf-8 -*-
import json
from collections import Counter
from scipy import stats
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ao=json.load(open("ao_all.json"))
ao=sorted(ao,key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(d=r["lotteryDate"],y=int(r["year"]),te=int(r["ns"])) for r in ao]
N=len(recs)
CNY={2020:"2020-01-25",2021:"2021-02-12",2022:"2022-02-01",2023:"2023-01-22",2024:"2024-02-10",2025:"2025-01-29",2026:"2026-02-17"}
Z=["马","蛇","龙","兔","虎","牛","鼠","猪","狗","鸡","猴","羊"]
def sx(n,d):
    y=int(d[:4]); yy=y if d>=CNY[y] else y-1
    return Z[((n-1)%12+(2026-yy)%12)%12]
NMB={y:{s:[n for n in range(1,50) if sx(n,f"{y}-06-01")==s] for s in ALL} for y in range(2020,2027)}
# 正确的尾卡方（尾0只有4码）
tail=Counter(r["te"]%10 for r in recs)
expt={t:(4 if t==0 else 5)/49*N for t in range(10)}
chi=sum((tail[t]-expt[t])**2/expt[t] for t in range(10))
pt=1-stats.chi2.cdf(chi,9)
print(f"[尾数·修正期望] 卡方={chi:.2f} df=9 p={pt:.4f}")
for t in range(10):
    z=(tail[t]-expt[t])/(expt[t]*(1-expt[t]/N))**0.5
    print(f"  尾{t}: {tail[t]:4d} 期望{expt[t]:6.1f} z={z:+.2f}")

c=Counter(); K=["TAIL3","TAIL3C13","TAIL2","SCORE13","BMTAIL","TAIL3HOT"]
st={k:dict(h=0,m=0) for k in K}
n=0
for i in range(200,N):
    r=recs[i]; te=r["te"]; y=r["y"]
    if sum(c.values())>0:
        def tf(t): return sum(c[x] for x in range(1,50) if x%10==t)
        topt=sorted(range(10),key=lambda t:(-tf(t),t))
        t3=[n2 for n2 in range(1,50) if n2%10 in topt[:3]]
        # 13码版：3热尾去掉频次最低的2个
        cut=sorted(t3,key=lambda x:(c[x],x))[:2]
        t3c=[x for x in t3 if x not in cut]
        t2=[n2 for n2 in range(1,50) if n2%10 in topt[:2]]
        bm=NMB[y][BM[y]]
        # 评分：尾频z + 号码频次 + 本命
        S=sum(c.values()); score={}
        for x in range(1,50):
            ex=(4 if x%10==0 else 5)/49*S
            zt=(tf(x%10)-ex)/max((ex*(1-ex/S))**0.5,1e-9)
            e2=S/49; zn=(c[x]-e2)/max((e2*(1-1/49))**0.5,1e-9)
            score[x]=1.2*zt+0.8*zn+(1.5 if x in bm else 0)
        sc=sorted(range(1,50),key=lambda x:(-score[x],x))[:13]
        # 本命5 + 热尾补足
        bt=set(bm)|{x for x in t3 if x not in bm}
        bt=sorted(bt,key=lambda x:(-tf(x%10),x))[:13]
        # 3热尾里取最近更热的（频次高的号码）
        t3h=sorted(t3,key=lambda x:(-c[x],x))[:13]
        n+=1
        for k,s in [("TAIL3",t3),("TAIL3C13",t3c),("TAIL2",t2),("SCORE13",sc),("BMTAIL",sorted(bt)),("TAIL3HOT",sorted(t3h))]:
            st[k]["m"]+=len(s)
            if te in s: st[k]["h"]+=1
    c[r["te"]]+=1
print(f"\n[walk-forward n={n}]")
out={}
for k in K:
    h=st[k]["h"]; m=st[k]["m"]/n; r_=h/n*100
    print(f"  {k:9s} 码{m:5.2f} 中{h:4d} 命中{r_:6.2f}% 错误{100-r_:6.2f}% 平衡线{m/46*100:6.2f}% 每元{r_-m/46*100:+.2f}%")
    out[k]=dict(h=h,n=n,rate=r_,codes=m,err=100-r_,roi=r_-m/46*100)
out["chi_tail"]=chi; out["p_tail"]=pt
json.dump(out,open("imp2.json","w"),ensure_ascii=False,indent=1)
