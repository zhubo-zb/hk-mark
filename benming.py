import json, itertools, numpy as np
rows=json.load(open("ao_all.json")); rows.sort(key=lambda r:(int(r["year"]),int(r["period"])))
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]; zi={z:i for i,z in enumerate(ALL)}
zidx=np.array([zi[r["numberList"][6]["shengXiao"]] for r in rows]); n=len(zidx)
dates=[r["lotteryDate"] for r in rows]
pa=np.arange(0,n-1,2); pb=pa+1

# 农历年起点 → 本命肖（号码 1,13,25,37,49 归它）
CNY=[("2020-01-25","鼠"),("2021-02-12","牛"),("2022-02-01","虎"),("2023-01-22","兔"),
     ("2024-02-10","龙"),("2025-01-29","蛇"),("2026-02-17","马")]
def benm(d):
    z=CNY[0][1]
    for s,zz in CNY:
        if d>=s: z=zz
    return z
bms=[benm(d) for d in dates]

def ev(percombo):
    hit=np.array([ALL[zidx[i]] in percombo[i] for i in range(n)])
    return hit.mean(), (hit[pa]|hit[pb]).mean(), hit

best=("鼠","虎","兔","龙","猴","猪")
s1,g1,_=ev([set(best)]*n)
print(f"固定 {''.join(best)}            单期 {s1*100:.2f}%  两期 {g1*100:.2f}%")

# 单期命中率最低的肖（用于替换）
single=np.array([(zidx==zi[z]).mean() for z in ALL])
order=np.argsort(single); print("单期率从低到高:",[(ALL[i],round(single[i]*100,2)) for i in order])

for drop_n in [1]:
  for rep in range(12):
    pass
# 策略B：本命肖在组合内则不变，不在则剔除组合内单期率最低者换成本命肖
combo=set(best)
perB=[]
for i in range(n):
    b=bms[i]; s=set(combo)
    if b not in s:
        cand=[z for z in s if z!=b]
        w=min(cand,key=lambda z:single[zi[z]])
        s.remove(w); s.add(b)
    perB.append(s)
s2,g2,_=ev(perB)
print(f"动态本命肖-替换              单期 {s2*100:.2f}%  两期 {g2*100:.2f}%  均{np.mean([len(x) for x in perB]):.2f}肖")

# 策略C：本命肖直接加（7肖）
perC=[set(best)|{bms[i]} for i in range(n)]
s3,g3,_=ev(perC)
print(f"本命肖直接加(7肖)            单期 {s3*100:.2f}%  两期 {g3*100:.2f}%  均{np.mean([len(x) for x in perC]):.2f}肖")

# 分年对比
yra=np.array([int(rows[i]["year"]) for i in pa])
print("\n分年 两期率：固定 vs 动态本命肖")
for y in sorted(set(yra.tolist())):
    k=yra==y
    hf=np.array([ALL[zidx[i]] in set(best) for i in range(n)]); hd=np.array([ALL[zidx[i]] in perB[i] for i in range(n)])
    a=(hf[pa][k]|hf[pb][k]).mean(); b=(hd[pa][k]|hd[pb][k]).mean()
    print(f"  {y}: 固定 {a*100:5.1f}%  动态 {b*100:5.1f}%  {'+' if b>a else ''}{(b-a)*100:.1f}  本命肖 2026段={bms[-1]}")

print("\n当前 2026 本命肖 =",bms[-1],"（号码 1,13,25,37,49）")
print("下期建议六肖 =",sorted(set(best)|{bms[-1]}))
