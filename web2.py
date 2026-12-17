import json, numpy as np
rows=json.load(open("ao_all.json")); rows.sort(key=lambda r:(int(r["year"]),int(r["period"])))
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]; zi={z:i for i,z in enumerate(ALL)}
n=len(rows); spec=np.array([zi[r["numberList"][6]["shengXiao"]] for r in rows])
set7=[{it["shengXiao"] for it in r["numberList"]} for r in rows]
set6=[{it["shengXiao"] for it in r["numberList"][:6]} for r in rows]
NUM2Z={}
for r in rows[-30:]:
    for it in r["numberList"]: NUM2Z[int(it["number"])]=it["shengXiao"]
w={z:sum(1 for num,zz in NUM2Z.items() if zz==z) for z in ALL}
pa=np.arange(1,n-1,2); pb=pa+1
def ev(P,label):
    h=np.array([ALL[spec[i]] in P[i] for i in range(1,n)])
    aa=np.arange(0,n-1,2)
    g=(h[aa]|h[np.minimum(aa+1,len(h)-1)]).mean()
    print(f"  {label:30s} 单期 {h.mean()*100:5.2f}%  两期 {g*100:5.2f}%  均{np.mean([len(P[i]) for i in range(1,n)]):.2f}肖")

print("=== 六肖：用【上一期】的信息挑，预测【本期】 ===")
P=[None]+[set(sorted([z for z in ALL if z not in set7[i-1]],key=lambda z:-w[z])[:6]) for i in range(1,n)]
ev(P,"上一期未出的肖里挑6个")
P=[None]+[set(sorted([z for z in ALL if z in set7[i-1]],key=lambda z:-w[z])[:6]) for i in range(1,n)]
ev(P,"上一期出过的肖里挑6个")
P=[None]+[set(sorted([z for z in ALL if z not in set6[i-1]],key=lambda z:-w[z])[:6]) for i in range(1,n)]
ev(P,"上一期平码未出的肖挑6个")
P=[None]+[{ALL[spec[i-1]]}|set(sorted([z for z in ALL if z!=ALL[spec[i-1]]],key=lambda z:-w[z])[:5]) for i in range(1,n)]
ev(P,"跟随上一期特肖(1+5)")
P=[None]+[set(sorted([z for z in ALL if z!=ALL[spec[i-1]]],key=lambda z:-w[z])[:6]) for i in range(1,n)]
ev(P,"避开上一期特肖")
print("\n  对照 固定底组 鼠牛虎兔龙猪: 单期 50.86%  两期 77.70%")
print("  对照 本命肖校准版:          单期 52.49%  两期 78.84%")

print("\n=== 上一期特肖 与 本期特肖 的 12x12 转移（是否真的是随机的）===")
M=np.zeros((12,12))
for i in range(1,n): M[spec[i-1],spec[i]]+=1
E=M.sum(1,keepdims=True)*M.sum(0,keepdims=True)/M.sum()
chi=((M-E)**2/E).sum(); from scipy.stats import chi2
print(f"  chi2={chi:.1f} df=121 p={1-chi2.cdf(chi,121):.3f}")
print("  对角线(连肖)占比:",round(np.trace(M)/M.sum()*100,2),"%  理论",round(100/12,2),"%" if False else "")
