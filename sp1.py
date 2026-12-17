# -*- coding: utf-8 -*-
import json
from collections import Counter
from math import log
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
te=[int(r["ns"]) for r in ao]; N=len(te)
print("N",N)
# 1 大小分布
small=sum(1 for x in te if x<=24)
print(f"小(1-24) {small}/{N} = {small/N*100:.2f}%  理论 {24/49*100:.2f}%")
# 2 跨度 |te_t - te_{t-1}|
sp=[abs(te[i]-te[i-1]) for i in range(1,N)]
c=Counter(sp)
print("跨度分布 top:",c.most_common(8))
# 卡方：理论 P(d=0)=1/49, P(d>0)=2(49-d)/2401
chi=0
for d in range(0,49):
    exp = N*(1/49) if d==0 else N*2*(49-d)/2401
    if exp<5: continue
    chi+=(c[d]-exp)**2/exp
print(f"跨度卡方 {chi:.2f} (df≈{sum(1 for d in range(49) if N*(1/49 if d==0 else 2*(49-d)/2401)>=5)-1})")
# 3 尾 x 大小 交叉
tab=Counter()
for x in te: tab[("S" if x<=24 else "L", x%10)]+=1
print("尾@大小:")
for t in range(10):
    s=tab[("S",t)]; l=tab[("L",t)]
    print(f"  尾{t}: 小{s} 大{l} 合计{s+l}")
# 4 大小转移
tr=Counter()
for i in range(1,N):
    a="S" if te[i-1]<=24 else "L"; b="S" if te[i]<=24 else "L"; tr[(a,b)]+=1
print("大小转移:",dict(tr))
# 5 上期大小 -> 本期尾 卡方
for st in ("S","L"):
    cc=Counter(te[i]%10 for i in range(1,N) if ("S" if te[i-1]<=24 else "L")==st)
    tot=sum(cc.values()); chi=0
    for t in range(10):
        n=tot*(4/49 if t==0 else 5/49)
        chi+=(cc[t]-n)**2/n
    print(f"  上期{st} 下期尾分布 卡方{chi:.2f} (df=9, 临界16.9@95%)", [cc[t] for t in range(10)])
# 6 上期跨度分箱 -> 下期尾
def binf(d):
    if d<=5: return 0
    if d<=10: return 1
    if d<=17: return 2
    if d<=25: return 3
    return 4
for b in range(5):
    cc=Counter(te[i]%10 for i in range(2,N) if binf(abs(te[i-1]-te[i-2]))==b)
    tot=sum(cc.values()); chi=0
    for t in range(10):
        n=tot*(4/49 if t==0 else 5/49); chi+=(cc[t]-n)**2/n
    print(f"  上期跨度箱{b} (n={tot}) 卡方{chi:.2f}", [cc[t] for t in range(10)])
# 7 尾差 Δ
d10=Counter((te[i]%10-te[i-1]%10)%10 for i in range(1,N))
print("尾差Δ:",[d10[t] for t in range(10)])
chi=0; n=N-1
for t in range(10):
    chi+=(d10[t]-n/10)**2/(n/10)
print(f"尾差均匀性 卡方{chi:.2f} df=9")
