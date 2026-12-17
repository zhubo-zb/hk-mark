# -*- coding: utf-8 -*-
import json
from collections import Counter
from scipy import stats
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ao=json.load(open("ao_all.json"))
if 334 not in {int(r["period"]) for r in ao if int(r["year"])==2026}:
    ao.append({"lotteryDate":"2026-11-30","year":"2026","period":334,"ns":"24",
               "numberList":[{"number":x} for x in "14,28,41,20,45,29,24".split(",")]})
ao=sorted(ao,key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(d=r["lotteryDate"],y=int(r["year"]),te=int(r["ns"])) for r in ao]
N=len(recs)
CNY={2020:"2020-01-25",2021:"2021-02-12",2022:"2022-02-01",2023:"2023-01-22",2024:"2024-02-10",2025:"2025-01-29",2026:"2026-02-17"}
Z=["马","蛇","龙","兔","虎","牛","鼠","猪","狗","鸡","猴","羊"]
def sx(n,d):
    y=int(d[:4]); yy=y if d>=CNY[y] else y-1
    return Z[((n-1)%12+(2026-yy)%12)%12]
NMB={y:{s:[n for n in range(1,50) if sx(n,f"{y}-06-01")==s] for s in ALL} for y in range(2020,2027)}

# 1) 全量号码频次卡方
cnt=Counter(r["te"] for r in recs)
exp=N/49
chi=sum((cnt[n]-exp)**2/exp for n in range(1,50))
p=1-stats.chi2.cdf(chi,48)
print(f"[号码] 全量{N}期 期望{exp:.2f} 卡方={chi:.2f} df=48 p={p:.4f}")
top=sorted(range(1,50),key=lambda n:(-cnt[n],n))
print("  最热10:",[(n,cnt[n]) for n in top[:10]])
print("  最冷10:",[(n,cnt[n]) for n in top[-10:]])

# 2) 尾数频次
tail=Counter(r["te"]%10 for r in recs)
tl=sorted(range(10),key=lambda t:-tail[t])
print("[尾数]",[(t,tail[t]) for t in tl])
chi_t=sum((tail[t]-N/10)**2/(N/10) for t in range(10))
print(f"  卡方={chi_t:.2f} df=9 p={1-stats.chi2.cdf(chi_t,9):.4f}")

# 3) 本命肖
bm_hit=sum(1 for r in recs if r["te"] in NMB[r["y"]][BM[r["y"]]])
print(f"[本命肖] {bm_hit}/{N} = {bm_hit/N*100:.2f}%  理论20/49? {5/49*100:.2f}%")

# 4) walk-forward 自适应
c=Counter(); wh={k:0 for k in ["HOT13","COLD13","TAIL3","BM5","COMBO","HOT13MIX"]}; n=0
for i in range(200,N):
    r=recs[i]; te=r["te"]; y=r["y"]
    if sum(c.values())>0:
        order=sorted(range(1,50),key=lambda x:(-c[x],x))
        hot13=set(order[:13]); cold13=set(order[-13:])
        topt=sorted(range(10),key=lambda t:(-sum(c[n2] for n2 in range(1,50) if n2%10==t),t))[:3]
        tail3={n2 for n2 in range(1,50) if n2%10 in topt}
        bm=set(NMB[y][BM[y]])
        combo=set(sorted(bm)[:5])|set([x for x in order[:12] if x not in bm][:8])
        mix=set(list(bm)[:5])|set([x for x in order[:12] if x not in bm][:4])|set([x for x in order[-6:] if x not in bm][:4])
        n+=1
        for k,s in [("HOT13",hot13),("COLD13",cold13),("TAIL3",tail3),("BM5",bm),("COMBO",combo),("HOT13MIX",mix)]:
            if te in s: wh[k]+=1
    c[r["te"]]+=1
print(f"[walk-forward] n={n}")
for k in ["HOT13","COLD13","TAIL3","BM5","COMBO","HOT13MIX"]:
    print(f"  {k:9s} {wh[k]:4d} {wh[k]/n*100:6.2f}%")

# 5) 前70%拟合，后30%验证
sp=int(N*0.7)
tr=Counter(r["te"] for r in recs[:sp]); va=recs[sp:]
o=sorted(range(1,50),key=lambda x:(-tr[x],x))
for lab,pool in [("热13",set(o[:13])),("冷13",set(o[-13:]))]:
    h=sum(1 for r in va if r["te"] in pool)
    print(f"[样本外 {lab}] {h}/{len(va)} = {h/len(va)*100:.2f}%")
trt=Counter(r["te"]%10 for r in recs[:sp])
t3=sorted(range(10),key=lambda t:-trt[t])[:3]
pool={x for x in range(1,50) if x%10 in t3}
h=sum(1 for r in va if r["te"] in pool)
print(f"[样本外 热3尾] {t3} {h}/{len(va)} = {h/len(va)*100:.2f}% 码数{len(pool)}")
json.dump(dict(N=N,chi=chi,p=p,chi_t=chi_t,p_t=1-stats.chi2.cdf(chi_t,9),
    bm=bm_hit,bm_rate=bm_hit/N*100,top10=[(n,cnt[n]) for n in top[:10]],cold10=[(n,cnt[n]) for n in top[-10:]],
    tails=[(t,tail[t]) for t in tl],wh={k:wh[k] for k in wh},whn=n),open("imp.json","w"),ensure_ascii=False)
