# -*- coding: utf-8 -*-
import json, datetime as dt
import numpy as np
from collections import Counter
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IDX={s:i for i,s in enumerate(ALL)}
ao=json.load(open("ao_all.json")); hk=json.load(open("hk_recs.json"))
aoseq=[r["numberList"][6]["shengXiao"] for r in sorted(ao,key=lambda r:(r["lotteryDate"],int(r["period"])))]
aod={r["lotteryDate"][:10]:r["numberList"][6]["shengXiao"] for r in ao}
hks=sorted(hk,key=lambda r:(r["date"],r["period"]))
hd={r["date"]:r["te"] for r in hks}

# 对齐数据
pair_self=[(aoseq[i-1],aoseq[i]) for i in range(1,len(aoseq))]
NS=[]
for r in hks:
    d=dt.date.fromisoformat(r["date"]); nd=(d+dt.timedelta(days=1)).isoformat()
    if nd in aod: NS.append((r["te"],aod[nd]))
pair_cross=NS
print(f"自身转移 {len(pair_self)} 对   港→澳次日 {len(pair_cross)} 对")

def scan(pairs,label):
    a=np.array([IDX[x] for x,y in pairs]); b=np.array([IDX[y] for x,y in pairs])
    n=len(a); res=[]
    from scipy.stats import chi2
    for M in range(4096):
        ma=np.array([(M>>i)&1 for i in range(12)],dtype=bool)
        ai=ma[a].astype(np.int64); bi=ma[b].astype(np.int64)
        c=np.bincount(ai*2+bi,minlength=4).astype(float)
        # 2x2 皮尔逊卡方
        tot=c.sum()
        r0=c[0]+c[1]; r1=c[2]+c[3]; s0=c[0]+c[2]; s1=c[1]+c[3]
        den=r0*r1*s0*s1
        if den==0: res.append((1.0,M)); continue
        chi=n*(c[0]*c[3]-c[1]*c[2])**2/den
        p=chi2.sf(chi,1)
        res.append((p,M))
    res.sort()
    ps=np.array([x[0] for x in res])
    print(f"\n=== {label} ===")
    print(f"  4096 个子集，最小 p = {ps[0]:.6f}，第 10 小 = {ps[9]:.6f}")
    print(f"  p<0.05 的个数 {int((ps<0.05).sum())}  (随机预期 204.8)")
    print(f"  p<0.01 的个数 {int((ps<0.01).sum())}  (预期 40.96)")
    print(f"  p<0.001 的个数 {int((ps<0.001).sum())} (预期 4.1)")
    # KS 均匀
    from scipy.stats import kstest
    ks=kstest(ps,"uniform"); print(f"  KS vs 均匀分布: D={ks.statistic:.4f} p={ks.pvalue:.3f}")
    # Bonferroni: 0.05/4096
    thr=0.05/4096
    print(f"  Bonferroni 阈值 {thr:.2e} → 通过 {int((ps<thr).sum())} 个")
    print("  最小 5 个:")
    for p,M in res[:5]:
        grp=[ALL[i] for i in range(12) if (M>>i)&1]
        grp2=[ALL[i] for i in range(12) if not ((M>>i)&1)]
        k=len(grp)
        # 覆盖率
        cov=sum(1 for x,y in pairs if y in grp)/n
        covA=sum(1 for x,y in pairs if x in grp)/n
        print(f"    p={p:.5f}  {k}肖 {''.join(grp)}  |  本期覆盖 {cov*100:.1f}%  上期覆盖 {covA*100:.1f}%")
    return res,ps

r1,p1=scan(pair_self,"澳彩自身 上期→本期")
r2,p2=scan(pair_cross,"港彩上期 → 澳彩次日")
np.save("p_self.npy",p1); np.save("p_cross.npy",p2)
json.dump({"self":[[p,M] for p,M in r1[:20]],"cross":[[p,M] for p,M in r2[:20]]},open("allattr.json","w"))
