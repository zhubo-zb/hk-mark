import json, itertools, numpy as np
from collections import Counter
rows=json.load(open("ao_all.json")); rows.sort(key=lambda r:(int(r["year"]),int(r["period"])))
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]; zi={z:i for i,z in enumerate(ALL)}
n=len(rows)
spec=np.array([zi[r["numberList"][6]["shengXiao"]] for r in rows])
nums=[[int(x) for x in r["numberList"][k]["number"]] for r in rows for k in range(7)]
flat=[(r["numberList"],) for r in rows]
set7=[]; set6=[]
for r in rows:
    s7={it["shengXiao"] for it in r["numberList"]}
    s6={it["shengXiao"] for it in r["numberList"][:6]}
    set7.append(s7); set6.append(s6)
# 2026 号码→生肖（用于理论权重）
NUM2Z={}
for r in rows[-30:]:
    for it in r["numberList"]: NUM2Z[int(it["number"])]=it["shengXiao"]

print("=== 检验1：本期 7 号覆盖了几个肖 ===")
c7=Counter(len(s) for s in set7); print("  平均",round(np.mean([len(s) for s in set7]),2),dict(sorted(c7.items())))

print("\n=== 检验2：下期特肖落在「本期已出的肖」里的比例 ===")
hit_in=[ALL[spec[i+1]] in set7[i] for i in range(n-1)]
p_obs=np.mean(hit_in)
# 理论：按号码权重
th=[]
for i in range(n-1):
    th.append(sum(1 for num,z in NUM2Z.items() if z in set7[i])/49)
p_th=np.mean(th)
print(f"  实测 {p_obs*100:.2f}%   按号码权重理论 {p_th*100:.2f}%   差 {(p_obs-p_th)*100:+.2f}")
z=(p_obs-p_th)/np.sqrt(p_th*(1-p_th)/len(hit_in)); print(f"  z={z:+.2f}")

print("\n=== 检验3：下期特肖落在「本期平码(6个)已出的肖」里的比例 ===")
th2=[]
for i in range(n-1):
    th2.append(sum(1 for num,z in NUM2Z.items() if z in set6[i])/49)
hit6=[ALL[spec[i+1]] in set6[i] for i in range(n-1)]
print(f"  实测 {np.mean(hit6)*100:.2f}%   理论 {np.mean(th2)*100:.2f}%   差 {(np.mean(hit6)-np.mean(th2))*100:+.2f}")

print("\n=== 检验4：六肖 = 本期未出的肖里选（按号码数从多到少取6）===")
pa=np.arange(0,n-1,2); pb=pa+1
def pick_from(pool_sets, k=6):
    out=[]
    for s in pool_sets:
        cand=[z for z in ALL if z not in s]
        cand.sort(key=lambda z:-sum(1 for num,zz in NUM2Z.items() if zz==z))
        out.append(set(cand[:k]))
    return out
for name,pool in [("本期未出的肖",set7),("本期平码未出的肖",set6)]:
    P=pick_from(pool)
    h=np.array([ALL[spec[i]] in P[i] for i in range(n)])
    g=(h[pa]|h[pb]).mean()
    print(f"  {name}: 单期 {h.mean()*100:.2f}%  两期 {g*100:.2f}%  均{np.mean([len(s) for s in P]):.2f}肖")

print("\n=== 检验5：本期出过的肖里选 6 个（热）===")
def pick_hot(pool_sets,k=6):
    out=[]
    for s in pool_sets:
        cand=[z for z in ALL if z in s]
        cand.sort(key=lambda z:-sum(1 for num,zz in NUM2Z.items() if zz==z))
        out.append(set(cand[:k]))
    return out
P=pick_hot(set7); h=np.array([ALL[spec[i]] in P[i] for i in range(n)])
print(f"  单期 {h.mean()*100:.2f}%  两期 {(h[pa]|h[pb]).mean()*100:.2f}%  均{np.mean([len(s) for s in P]):.2f}肖")

print("\n=== 检验6：特码尾数 → 下期特肖（卡方）===")
tail=np.array([int(r["ns"])%10 for r in rows])
M=np.zeros((10,12))
for i in range(n-1): M[tail[i],spec[i+1]]+=1
E=M.sum(1,keepdims=True)*M.sum(0,keepdims=True)/M.sum()
chi=((M-E)**2/E).sum(); df=(10-1)*(12-1)
from scipy.stats import chi2
print(f"  chi2={chi:.1f} df={df} p={1-chi2.cdf(chi,df):.3f}")

print("\n=== 检验7：特码单双 / 大小 → 下期特肖 ===")
par=np.array([int(r["ns"])%2 for r in rows])
big=np.array([1 if int(r["ns"])>=25 else 0 for r in rows])
for name,arr,k in [("单双",par,2),("大小",big,2)]:
    M=np.zeros((k,12))
    for i in range(n-1): M[arr[i],spec[i+1]]+=1
    E=M.sum(1,keepdims=True)*M.sum(0,keepdims=True)/M.sum()
    chi=((M-E)**2/E).sum(); df=(k-1)*11
    print(f"  {name}: chi2={chi:.1f} df={df} p={1-chi2.cdf(chi,df):.3f}")

print("\n=== 检验8：六肖含「本期特肖」固定六肖 vs 不含 ===")
cur=set("鼠牛虎兔龙猪")
for tag,fn in [("跟随本期特肖",lambda i: {ALL[spec[i]]} | set(sorted([z for z in ALL if z not in {ALL[spec[i]]}],key=lambda z:-sum(1 for num,zz in NUM2Z.items() if zz==z))[:5])),
               ("避开本期特肖",lambda i: set(sorted([z for z in ALL if z!=ALL[spec[i]]],key=lambda z:-sum(1 for num,zz in NUM2Z.items() if zz==z))[:6]))]:
    P=[fn(i) for i in range(n)]
    h=np.array([ALL[spec[i]] in P[i] for i in range(n)])
    print(f"  {tag}: 单期 {h.mean()*100:.2f}%  两期 {(h[pa]|h[pb]).mean()*100:.2f}%")
