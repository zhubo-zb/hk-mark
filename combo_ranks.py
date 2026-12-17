import json, itertools, numpy as np
rows=json.load(open("ao_all.json")); rows.sort(key=lambda r:(int(r["year"]),int(r["period"])))
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]; zi={z:i for i,z in enumerate(ALL)}
zs=np.array([zi[r["numberList"][6]["shengXiao"]] for r in rows]); n=len(zs)
yr=np.array([int(r["year"]) for r in rows])
pa=np.arange(0,n-1,2); pb=pa+1; G=len(pa); yra=yr[pa]
combos=list(itertools.combinations(ALL,6)); C=len(combos)
ok=np.zeros((C,n),bool)
for i,c in enumerate(combos):
    m=np.zeros(12,bool); m[[zi[z] for z in c]]=True; ok[i]=m[zs]
grp=ok[:,pa]|ok[:,pb]          # C x 1224
single=ok.mean(axis=1)
tot=grp.mean(axis=1)
years=sorted(set(yra.tolist()))
yrrate=np.stack([grp[:,yra==y].mean(axis=1) for y in years],axis=1)  # C x 7
miny=yrrate.min(axis=1); std=yrrate.std(axis=1)
last3=grp[:,np.isin(yra,[2024,2025,2026])].mean(axis=1)
last500=grp[:,-250:].mean(axis=1)
y2026=grp[:,yra==2026].mean(axis=1)

def topn(score,k=5):
    idx=np.argsort(-score)[:k]
    return [{"combo":"".join(combos[i]),"v":round(float(score[i])*100,2),"tot":round(float(tot[i])*100,2),
             "miny":round(float(miny[i])*100,2),"std":round(float(std[i])*100,2)} for i in idx]

ranks={
 "全样本命中最高":topn(tot),
 "最差年最高（最稳）":topn(miny),
 "年度波动最小":topn(-std),
 "近三年（24-26）最高":topn(last3),
 "近 500 期最高":topn(last500),
 "2026 当年最高":topn(y2026),
}
for k,v in ranks.items():
    print(f"\n【{k}】")
    for r in v: print(f"   {r['combo']}  {r['v']:.2f}%(该指标)  全样本{r['tot']:.2f}%  最差年{r['miny']:.2f}%  标准差{r['std']:.2f}")

print("\n=== 高分组合的核心肖（Top100 组合中各肖出现次数）===")
idx=np.argsort(-tot)[:100]
cnt=[0]*12
for i in idx:
    for z in combos[i]: cnt[zi[z]]+=1
for z,c in sorted(zip(ALL,cnt),key=lambda x:-x[1]):
    print(f"   {z}: {c}/100  ({c}%)")

print("\n=== 各年最优组合 ===")
for j,y in enumerate(years):
    i=int(np.argmax(yrrate[:,j]))
    print(f"   {y}: {''.join(combos[i])}  当年 {yrrate[i,j]*100:.1f}%  全样本 {tot[i]*100:.2f}%")

out={"ranks":ranks,"core":{z:int(c) for z,c in zip(ALL,cnt)},
     "years":{str(y):{"combo":"".join(combos[int(np.argmax(yrrate[:,j]))]),"rate":round(float(yrrate[:,j].max())*100,1)} for j,y in enumerate(years)}}
json.dump(out,open("combo_ranks.json","w"),ensure_ascii=False,indent=1)
