import json, itertools, numpy as np, math
rows=json.load(open("ao_all.json")); rows.sort(key=lambda r:(int(r["year"]),int(r["period"])))
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]; zi={z:i for i,z in enumerate(ALL)}
zs=np.array([zi[r["numberList"][6]["shengXiao"]] for r in rows]); n=len(zs)
pa=np.arange(0,n-1,2); pb=pa+1; G=len(pa); half=G//2
combos=list(itertools.combinations(ALL,6)); C=len(combos)
okmat=np.zeros((C,n),bool)
for i,c in enumerate(combos):
    m=np.zeros(12,bool); m[[zi[z] for z in c]]=True; okmat[i]=m[zs]
single=okmat.mean(axis=1)
best_i=int((( (okmat[:,pa].astype(int)+okmat[:,pb])>0).mean(axis=1)).argmax())
BASE=((okmat[:,pa][best_i]|okmat[:,pb][best_i])).mean()*100
print(f"同组最优 {''.join(combos[best_i])} = {BASE:.2f}%")

print("\n=== A. 全部 924×924 组合对（第1期X + 第2期Y）===")
Xset=np.argsort(-single)[:60]   # 第1期只用单期率前60
Xs=okmat[Xset][:,pa]            # 60 x 1224
Ys=okmat[:,pb]                  # 924 x 1224
best=(0,None,None)
step=10
for i0 in range(0,len(Xset),step):
    blk=(Xs[i0:i0+step,None,:] | Ys[None,:,:]).mean(axis=2)
    idx=np.unravel_index(blk.argmax(),blk.shape)
    if blk[idx]*100>best[0]: best=(blk[idx]*100, Xset[i0+idx[0]], idx[1])
print(f"最优对：第1期 {''.join(combos[best[1]])} + 第2期 {''.join(combos[best[2]])} = {best[0]:.2f}%")
# 显著性
p=best[0]/100; se=math.sqrt(p*(1-p)/G); z=(p-BASE/100)/se
print(f"比同组最优高 {best[0]-BASE:+.2f} 点, z={z:+.2f}  （14400+ 次搜索，需 z>4 才可信）")
# 样本外：前半挑、后半验
bf=(Xs[:, :half][:,None,:] | Ys[:, :half][None,:,:]).mean(axis=2)
i1,i2=np.unravel_index(bf.argmax(),bf.shape)
oosh=(Xs[i1, half:] | Ys[i2, half:]).mean()*100
print(f"前半挑最优对 {''.join(combos[Xset[i1]])}+{''.join(combos[i2])} 前半{bf.max()*100:.2f}% → 后半实测 {oosh:.2f}%（同组基线后半 {((okmat[best_i][pa]|okmat[best_i][pb])[half:]).mean()*100:.2f}%）")

print("\n=== B. 第1期空的组里，第2期换哪个组合最强 ===")
first=okmat[best_i][pa]; emp=~first
print(f"第1期空 {emp.sum()} 组，第2期同组合命中 {okmat[best_i][pb][emp].mean()*100:.2f}%")
sub=okmat[:,pb][:,emp]
r=sub.mean(axis=1)*100
top=np.argsort(-r)[:5]
for t in top: print(f"   {''.join(combos[t])}  {r[t]:.2f}%")
base2=okmat[best_i][pb][emp].mean()*100
se2=math.sqrt(base2/100*(1-base2/100)/emp.sum())
print(f"最高 {r.max():.2f}% vs 同组合 {base2:.2f}%，差 {r.max()-base2:+.2f} 点, z={(r.max()/100-base2/100)/se2:+.2f}（924 次搜索门槛 z>3.9）")

print("\n=== C. 理论天花板 ===")
p1=okmat[best_i][:,pa].mean(); p2=okmat[best_i][:,pb].mean()
both=((okmat[best_i][:,pa])&(okmat[best_i][:,pb])).mean()
empirical=(okmat[best_i][:,pa]|okmat[best_i][:,pb]).mean()
indep=1-(1-p1)*(1-p2)
print(f"单期 p1={p1*100:.2f}% p2={p2*100:.2f}%  独立上限 1-(1-p)²={indep*100:.2f}%")
print(f"实测两期 {empirical*100:.2f}%  相关增益 {(empirical-indep)*100:+.2f} 点")
print(f"双中 {both*100:.2f}% (独立期望 {p1*p2*100:.2f}%)")
# 用单期最高 p 计算上限
pmax=single.max()
print(f"全局单期最高 {pmax*100:.2f}% → 独立上限 {((1-(1-pmax)**2))*100:.2f}%")
print(f"加上实测相关增益 → 六肖两期天花板约 {((1-(1-pmax)**2)+(empirical-indep))*100:.2f}%")

print("\n=== D. 条件动态：第1期空后换互补/右邻6肖 ===")
def two_with_cond(rule):
    hit=0
    for a,b in zip(pa,pb):
        if okmat[best_i][a]: hit+=1; continue
        sel=rule(zs[a])
        hit += 1 if zs[b] in sel else 0
    return hit/G*100
S=set([zi[z] for z in combos[best_i]])
print(f"  空后换互补6肖: {two_with_cond(lambda z: set(range(12))-S):.2f}%")
print(f"  空后换原组合:   {two_with_cond(lambda z: S):.2f}%")
for k in (0,1,3,6):
    print(f"  空后换『上期特肖+{k}起6肖』: {two_with_cond(lambda z,k=k: {(z+k+t)%12 for t in range(6)}):.2f}%")
