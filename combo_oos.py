import json, itertools, numpy as np
rows=json.load(open("ao_all.json")); rows.sort(key=lambda r:(int(r["year"]),int(r["period"])))
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]; zi={z:i for i,z in enumerate(ALL)}
zs=np.array([zi[r["numberList"][6]["shengXiao"]] for r in rows]); n=len(zs)
yr=np.array([int(r["year"]) for r in rows])
pa=np.arange(0,n-1,2); pb=pa+1; yra=yr[pa]
combos=list(itertools.combinations(ALL,6)); C=len(combos)
ok=np.zeros((C,n),bool)
for i,c in enumerate(combos):
    m=np.zeros(12,bool); m[[zi[z] for z in c]]=True; ok[i]=m[zs]
grp=ok[:,pa]|ok[:,pb]
years=sorted(set(yra.tolist()))
print("=== 样本外：用之前全部数据选最优六肖，押下一年 ===")
tot_hit=0; tot_g=0; lines=[]
for j in range(1,len(years)):
    tr=np.isin(yra,years[:j]); te=yra==years[j]
    best=int(np.argmax(grp[:,tr].mean(axis=1)))
    r=grp[best,te].mean()
    train=grp[best,tr].mean()
    lines.append({"y":years[j],"combo":"".join(combos[best]),"train":round(train*100,1),"test":round(r*100,1)})
    tot_hit+=grp[best,te].sum(); tot_g+=te.sum()
    print(f"  {years[j]}: 用{years[0]}-{years[j-1]}选 {''.join(combos[best])}  训练{train*100:.1f}% → 实际 {r*100:.1f}%  ({grp[best,te].sum()}/{te.sum()})")
print(f"  合并样本外 {tot_hit}/{tot_g} = {tot_hit/tot_g*100:.2f}%")

print("\n=== 样本外：用最近 2 年滚动 ===")
h2=0; g2=0
for j in range(2,len(years)):
    tr=np.isin(yra,[years[j-2],years[j-1]]); te=yra==years[j]
    best=int(np.argmax(grp[:,tr].mean(axis=1)))
    r=grp[best,te].mean(); h2+=grp[best,te].sum(); g2+=te.sum()
    print(f"  {years[j]}: {''.join(combos[best])}  训练{grp[best,tr].mean()*100:.1f}% → 实际 {r*100:.1f}%")
print(f"  合并 {h2}/{g2} = {h2/g2*100:.2f}%")

print("\n=== 对照 ===")
fix=int(np.argmax(grp.mean(axis=1)))
print(f"  固定全样本最优 {''.join(combos[fix])}: 全样本 {grp[fix].mean()*100:.2f}%")
print(f"  各年前视最优平均 {np.mean([grp[:,yra==y].max() for y in years])*100:.2f}%（不可实施）")

json.dump({"oos_all":[{"y":l["y"],"combo":l["combo"],"train":l["train"],"test":l["test"]} for l in lines],
           "oos_all_rate":round(tot_hit/tot_g*100,2),
           "fixed_combo":"".join(combos[fix]),"fixed_rate":round(grp[fix].mean()*100,2),
           "lookahead_avg":round(float(np.mean([grp[:,yra==y].max() for y in years])*100),2)},
          open("combo_oos.json","w"),ensure_ascii=False,indent=1)
