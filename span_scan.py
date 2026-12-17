import json, math, itertools
import numpy as np
from collections import Counter, defaultdict
rows=json.load(open("ao_all.json")); rows.sort(key=lambda r:(int(r["year"]),int(r["period"])))
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]; zi={z:i for i,z in enumerate(ALL)}
zs=np.array([zi[r["numberList"][6]["shengXiao"]] for r in rows]); n=len(zs)
yr=np.array([int(r["year"]) for r in rows])
pa=np.arange(0,n-1,2); pb=pa+1; G=len(pa)

# 位移与跨度
d=(zs[1:]-zs[:-1])%12
span=np.minimum(d,12-d)
print("位移 d 分布（12格）:")
c=Counter(d.tolist())
for k in range(12): print(f"  d=+{k:<2} {c[k]:>4}  {c[k]/len(d)*100:5.2f}%")
print("\n跨度（min(d,12-d)）分布 0-6:")
cs=Counter(span.tolist())
for k in range(7):
    exp = [1,2,2,2,2,2,1][k]/12*100
    print(f"  跨度{k}: {cs[k]:>4}  {cs[k]/len(span)*100:5.2f}%   (理论{exp:.2f}%)")

def span_set(center, lo, hi):
    """以 center 为中心，跨度在 [lo,hi] 的肖集合"""
    s=set()
    for k in range(lo,hi+1):
        s.add((center+k)%12); s.add((center-k)%12)
    return s

def eval_rule(fn, label):
    ok=np.zeros(n,bool)
    for i in range(1,n):
        ok[i]=zs[i] in fn(int(zs[i-1]))
    single=ok[1:].mean()*100
    two=((ok[pa]|ok[pb])).mean()*100
    return single,two,ok

print("\n=== 跨度选肖（以上一期特肖为中心）单期 / 两期 ===")
BASE_S=51.84; BASE_T=77.70
for lo,hi in [(0,0),(1,1),(0,1),(1,2),(0,2),(1,3),(2,3),(0,3),(1,4),(2,4),(3,3),(4,4),(5,5),(6,6),(0,4),(1,5)]:
    cnt=len(span_set(0,lo,hi))
    s,t,ok=eval_rule(lambda c,lo=lo,hi=hi: span_set(c,lo,hi), f"跨度{lo}-{hi}")
    print(f"  跨度 {lo}-{hi} （{cnt} 肖）: 单期 {s:5.2f}%  两期 {t:5.2f}%")
# 反向：只用奇数/偶数跨度
for parity,name in [(0,"偶跨度 0,2,4,6"),(1,"奇跨度 1,3,5")]:
    def f(c,p=parity): return {((c+k)%12) for k in range(12) if min(k,12-k)%2==p}
    cnt=len(f(0)); s,t,ok=eval_rule(f,name)
    print(f"  {name}（{cnt} 肖）: 单期 {s:.2f}%  两期 {t:.2f}%")

print("\n=== 组内跨度（第1期特肖 → 第2期特肖）===")
dg=(zs[pb]-zs[pa])%12; spg=np.minimum(dg,12-dg)
cg=Counter(spg.tolist())
for k in range(7):
    print(f"  跨度{k}: {cg[k]:>4}  {cg[k]/G*100:5.2f}%")

print("\n=== 跨度是否可预测：上一跨度 → 下一跨度 ===")
tr=np.zeros((7,7),int)
for i in range(len(span)-1): tr[span[i],span[i+1]]+=1
print("  行=上期跨度, 列=下期跨度（行归一化 %）")
for i in range(7):
    tot=tr[i].sum()
    print("   "+" ".join(f"{tr[i,j]/tot*100:5.1f}" for j in range(7)) + f"   n={tot}")
from scipy.stats import chi2_contingency
chi2,pv,_,_=chi2_contingency(tr[tr.sum(axis=1)>0])
print(f"  卡方={chi2:.1f} 自由度={(tr.sum(axis=1)>0).sum()-1} p={pv:.3f}")

print("\n=== 最近 20 期跨度（含期号/特肖）===")
for i in range(n-20,n):
    dd=int((zs[i]-zs[i-1])%12); s=int(min(dd,12-dd))
    print(f"  {rows[i]['period']}期 {rows[i]['numberList'][6]['number']} {ALL[zs[i]]}  上期{ALL[zs[i-1]]} 位移{dd:>2} 跨度{s}")

print("\n=== 若下期按跨度选肖，各跨度近 300 期频率 ===")
recent=span[-300:]; cr=Counter(recent.tolist())
for k in range(7): print(f"  跨度{k}: {cr[k]/len(recent)*100:5.2f}%（全样本 {cs[k]/len(span)*100:.2f}%）")
