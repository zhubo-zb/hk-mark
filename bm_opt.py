import json, itertools, numpy as np
rows=json.load(open("ao_all.json")); rows.sort(key=lambda r:(int(r["year"]),int(r["period"])))
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]; zi={z:i for i,z in enumerate(ALL)}
n=len(rows); spec=np.array([zi[r["numberList"][6]["shengXiao"]] for r in rows])
years=np.array([int(r["year"]) for r in rows]); dates=[r["lotteryDate"] for r in rows]
pa=np.arange(0,n-1,2); pb=pa+1; yra=years[pa]
CNY=[("2020-01-25","鼠"),("2021-02-12","牛"),("2022-02-01","虎"),("2023-01-22","兔"),
     ("2024-02-10","龙"),("2025-01-29","蛇"),("2026-02-17","马")]
def benm(d):
    z=CNY[0][1]
    for s,zz in CNY:
        if d>=s: z=zz
    return z
bidx=np.array([zi[benm(d)] for d in dates])
print("各期本命肖索引分布:",dict(zip(ALL,np.bincount(bidx,minlength=12))))

def score(c5):
    mask=np.zeros(12,bool); mask[[zi[z] for z in c5]]=True
    hit=(mask[spec])|(spec==bidx)          # 本命肖 OR 5固定肖
    g=hit[pa]|hit[pb]
    return hit.mean(), g.mean()

res=[]
for c5 in itertools.combinations(ALL,5):
    s1,g1=score(c5)
    res.append((g1,s1,c5))
res.sort(reverse=True)
print("\n=== 462 种「本命肖 + 5 固定肖」两期最优 Top12 ===")
for g,s,c in res[:12]:
    print(f"  {' '.join(c):14s} 两期 {g*100:5.2f}%  单期 {s*100:5.2f}%")
print("\n  分布: 最高",round(res[0][0]*100,2),"最低",round(res[-1][0]*100,2),
      "中位",round(np.median([x[0] for x in res])*100,2),"均值",round(np.mean([x[0] for x in res])*100,2))

print("\n=== 分年：最优 vs 现用底组(鼠牛虎兔龙猪+替换) ===")
best=res[0][2]
C0=set("鼠牛虎兔龙猪")
single={z:(spec==zi[z]).mean() for z in ALL}
def dyn(i):
    b=ALL[bidx[i]]; C=set(C0)
    if b in C: return C
    w=min(C,key=lambda z:single[z]); C.discard(w); C.add(b); return C
hA=np.array([ALL[spec[i]] in dyn(i) for i in range(n)])
maskB=np.zeros(12,bool); maskB[[zi[z] for z in best]]=True
hB=(maskB[spec])|(spec==bidx)
for y in sorted(set(yra.tolist())):
    m=yra==y
    a=(hA[pa][m]|hA[pb][m]).mean(); b=(hB[pa][m]|hB[pb][m]).mean()
    print(f"  {y}: 现用 {a*100:5.1f}%   新 {b*100:5.1f}%   {(b-a)*100:+5.1f}")

print("\n=== 样本外：2020-2023 定 5 固定肖，2024-2026 验证 ===")
tr=years[[0,-1]][0]
mtr=np.isin(years,[2020,2021,2022,2023]); mte=years>=2024
cand=[]
for c5 in itertools.combinations(ALL,5):
    mask=np.zeros(12,bool); mask[[zi[z] for z in c5]]=True
    hit=(mask[spec])|(spec==bidx)
    r=(hit[pa][mtr[pa]]|hit[pb][mtr[pb]]).mean()
    cand.append((r,c5,hit))
cand.sort(key=lambda x:-x[0])
print("  前半最优 Top5:")
for r,c5,hit in cand[:5]:
    te=(hit[pa][mte[pa]]|hit[pb][mte[pb]]).mean()
    print(f"    {' '.join(c5):14s} 前半 {r*100:5.2f}%  ->  后半实测 {te*100:5.2f}%")
tb=cand[0][1]; mask=np.zeros(12,bool); mask[[zi[z] for z in tb]]=True
hit=(mask[spec])|(spec==bidx)
print(f"  前半最优押后半: {(hit[pa][mte[pa]]|hit[pb][mte[pb]]).mean()*100:.2f}%")
print(f"  全样本最优押后半: {res[0][0]*100:.2f}% (含后半，不可比)")
