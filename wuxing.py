# -*- coding: utf-8 -*-
import json, itertools, datetime as dt
from collections import Counter, defaultdict

ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
GAN="甲乙丙丁戊己庚辛壬癸"; ZHI="子丑寅卯辰巳午未申酉戌亥"
G5={"甲":"木","乙":"木","丙":"火","丁":"火","戊":"土","己":"土","庚":"金","辛":"金","壬":"水","癸":"水"}
Z5={"子":"水","丑":"土","寅":"木","卯":"木","辰":"土","巳":"火","午":"火","未":"土",
    "申":"金","酉":"金","戌":"土","亥":"水"}
SX5={"虎":"木","兔":"木","蛇":"火","马":"火","牛":"土","龙":"土","羊":"土","狗":"土",
     "猴":"金","鸡":"金","鼠":"水","猪":"水"}
W=["木","火","土","金","水"]
SHENG={W[i]:W[(i+1)%5] for i in range(5)}      # 我生
KE={W[i]:W[(i+2)%5] for i in range(5)}          # 我克

def rel(day5, sx5):
    """以日五行为我，返回该生肖与我的关系"""
    if day5==sx5: return "比和"
    if SHENG[day5]==sx5: return "我生"
    if SHENG[sx5]==day5: return "生我"
    if KE[day5]==sx5: return "我克"
    if KE[sx5]==day5: return "克我"
    return "?"

def ganzhi(d):
    jdn=d.toordinal()+1721425
    k=(jdn+49)%60
    return GAN[k%10], ZHI[k%12]

rows=json.load(open("ao_all.json"))
rows.sort(key=lambda r:(r["lotteryDate"], r["period"]))

recs=[]
for r in rows:
    y,m,dd=map(int,r["lotteryDate"][:10].split("-"))
    d=dt.date(y,m,dd)
    g,z=ganzhi(d)
    recs.append(dict(date=r["lotteryDate"][:10], period=r["period"], year=r["year"],
                     te=r["numberList"][6]["shengXiao"], teNum=r["numberList"][6]["number"],
                     g=g, z=z, g5=G5[g], z5=Z5[z]))
print("期数", len(recs))
print("首末", recs[0]["date"], recs[0]["g"]+recs[0]["z"], recs[-1]["date"], recs[-1]["g"]+recs[-1]["z"])

# 校验：2026-11-29 是什么日
for r in recs[-4:]:
    print(r["date"], r["period"], r["g"]+r["z"], r["g5"], r["z5"], "特", r["te"], r["teNum"])

# ---------- 1. 五行层面有没有信号 ----------
def chi(obs, ncol):
    n=sum(obs.values()); import math
    rowsd=defaultdict(float); cold=defaultdict(float)
    for (a,b),v in obs.items(): rowsd[a]+=v; cold[b]+=v
    x=0
    for (a,b),v in obs.items():
        e=rowsd[a]*cold[b]/n
        if e>0: x+=(v-e)**2/e
    return x, (len(rowsd)-1)*(ncol-1)

c1=Counter((r["g5"], r["te"]) for r in recs)
x,df=chi(c1,12); print(f"\n日干五行→特肖  chi2={x:.1f} df={df} p={1-__import__('scipy.stats',fromlist=['chi2']).chi2.cdf(x,df):.4f}")
c2=Counter((r["z5"], r["te"]) for r in recs)
x,df=chi(c2,12); print(f"日支五行→特肖  chi2={x:.1f} df={df} p={1-__import__('scipy.stats',fromlist=['chi2']).chi2.cdf(x,df):.4f}")

# 单肖的五行关系分布：到底哪种关系更常出
relcnt=Counter()
relhit=Counter()
for r in recs:
    for sx in ALL:
        pass
# 每个生肖相对当期日五行的关系，统计"特肖属于该类关系"的次数/机会数
opp=Counter(); hit=Counter()
for r in recs:
    for sx in ALL:
        k=rel(r["g5"], SX5[sx]); opp[k]+=1
        if sx==r["te"]: hit[k]+=1
print("\n日干五行 vs 特肖的关系命中率（按号码权重应≈1/12=8.33%）")
for k in ["比和","生我","我生","我克","克我"]:
    print(f"  {k:4s} {hit[k]:4d}/{opp[k]:5d} = {hit[k]/opp[k]*100:5.2f}%")

json.dump([{k:r[k] for k in ("date","period","year","te","teNum","g","z","g5","z5")} for r in recs],
          open("wx_recs.json","w"), ensure_ascii=False)
