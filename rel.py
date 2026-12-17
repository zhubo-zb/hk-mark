# -*- coding: utf-8 -*-
import json, datetime as dt
import numpy as np
from scipy.stats import chi2_contingency, pearsonr, spearmanr, binomtest
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IDX={s:i for i,s in enumerate(ALL)}
ao=json.load(open("ao_all.json"))
def info(r):
    nl=r["numberList"]
    return dict(d=r["lotteryDate"][:10], te=nl[6]["shengXiao"], num=int(nl[6]["number"]),
                col=nl[6]["color"], plains=[int(x["number"]) for x in nl[:6]])
A={}
for r in ao: A[info(r)["d"]]=info(r)
hs={}
for r in json.load(open("hk_all.json")):
    hs.setdefault((r["lotteryDate"],str(r["period"])),r)
hks=sorted(hs.values(),key=lambda r:(r["lotteryDate"],int(r["period"])))
Hd={info(r)["d"]:info(r) for r in hks}
same=sorted(set(A)&set(Hd))
SA=[(Hd[d],A[d]) for d in same]
NB=[]
for r in hks:
    d=dt.date.fromisoformat(r["lotteryDate"][:10]); nd=(d+dt.timedelta(days=1)).isoformat()
    if nd in A: NB.append((info(r),A[nd]))
print(f"同日 {len(SA)} 对   港期→澳次日 {len(NB)} 对\n")

def suite(P,name):
    out=[]; n=len(P)
    def add(k,stat,df,p): out.append(dict(k=k,stat=stat,df=df,p=p))
    t=[[0]*12 for _ in range(12)]
    for x,y in P: t[IDX[x["te"]]][IDX[y["te"]]]+=1
    c,p,d,_=chi2_contingency(t); add("特肖 12×12",f"χ²={c:.1f}",f"df={d}",p)
    t=[[0]*10 for _ in range(10)]
    for x,y in P: t[x["num"]%10][y["num"]%10]+=1
    c,p,d,_=chi2_contingency(t); add("特尾 10×10",f"χ²={c:.1f}",f"df={d}",p)
    x1=np.array([x["num"] for x,y in P]); y1=np.array([y["num"] for x,y in P])
    r,p=pearsonr(x1,y1); add("特码 Pearson r",f"r={r:+.4f}",f"n={n}",p)
    r,p=spearmanr(x1,y1); add("特码 Spearman ρ",f"ρ={r:+.4f}",f"n={n}",p)
    t=[[0]*3 for _ in range(3)]
    for x,y in P: t[x["col"]-1][y["col"]-1]+=1
    c,p,d,_=chi2_contingency(t); add("波色 3×3",f"χ²={c:.1f}",f"df={d}",p)
    t=[[0]*2 for _ in range(2)]
    for x,y in P: t[0 if x["num"]<=24 else 1][0 if y["num"]<=24 else 1]+=1
    c,p,d,_=chi2_contingency(t); add("大小 2×2",f"χ²={c:.1f}",f"df={d}",p)
    t=[[0]*2 for _ in range(2)]
    for x,y in P: t[x["num"]%2][y["num"]%2]+=1
    c,p,d,_=chi2_contingency(t); add("单双 2×2",f"χ²={c:.1f}",f"df={d}",p)
    k=sum(1 for x,y in P if y["num"] in x["plains"])
    add("澳特落入港6平码",f"{k}/{n}={k/n*100:.2f}%",f"理论 12.24%",binomtest(k,n,6/49).pvalue)
    k=sum(1 for x,y in P if x["num"] in y["plains"])
    add("港特落入澳6平码",f"{k}/{n}={k/n*100:.2f}%",f"理论 12.24%",binomtest(k,n,6/49).pvalue)
    k=sum(1 for x,y in P if x["te"]==y["te"])
    add("同肖率",f"{k}/{n}={k/n*100:.2f}%",f"理论 8.33%",binomtest(k,n,1/12).pvalue)
    diffs=[abs(y["num"]-x["num"]) for x,y in P]
    add("特码差值均值",f"{np.mean(diffs):.2f}",f"理论 16.33",None)
    print(f"=== {name} ===")
    for o in out:
        pv="—" if o["p"] is None else (f"{o['p']:.4f}"+("  *" if o["p"]<0.0045 else ""))
        print(f"  {o['k']:20s} {o['stat']:>18s}  {o['df']:>10s}  p={pv}")
    print()
    return out

a=suite(SA,"A 同日对齐（同一天两边都开）")
b=suite(NB,"B 港彩某期 → 澳彩次日")
json.dump(dict(n1=len(SA),n2=len(NB),a=a,b=b),open("rel.json","w"),ensure_ascii=False)
