import json, itertools, numpy as np, math
from collections import Counter
rows=json.load(open("ao_all.json")); rows.sort(key=lambda r:(int(r["year"]),int(r["period"])))
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]; zi={z:i for i,z in enumerate(ALL)}
zs=np.array([zi[r["numberList"][6]["shengXiao"]] for r in rows]); n=len(zs)
pa=np.arange(0,n-1,2); pb=pa+1; G=len(pa)
def mask(combo):
    m=np.zeros(12,bool); m[[zi[z] for z in combo]]=True; return m

def two_rate(ok):
    k=(ok[pa].astype(int)+ok[pb].astype(int))
    return (k>0).sum()/G*100

# 全 924 组合，单期率排序
combos=list(itertools.combinations(ALL,6))
single=np.zeros(len(combos)); okmat=np.zeros((len(combos),n),bool)
for i,c in enumerate(combos):
    m=mask(c); okmat[i]=m[zs]; single[i]=okmat[i].mean()
base=np.array([two_rate(okmat[i]) for i in range(len(combos))])
best_i=int(base.argmax())
print(f"924 组合同组两期 最高 {''.join(combos[best_i])} {base[best_i]:.2f}%")
BASE=base[best_i]

order=np.argsort(-single)[:120]
print(f"\n=== 方向1：两期各用不同组合（前120×120=14400 对）===")
A=okmat[order][:,pa]; B=okmat[order][:,pb]
best=(0,None,None)
chunk=40
for i0 in range(0,120,chunk):
    for j0 in range(0,120,chunk):
        blk=(A[i0:i0+chunk,None,:]|B[None,j0:j0+chunk,:]).mean(axis=2)
        idx=np.unravel_index(blk.argmax(),blk.shape)
        v=blk[idx]*100
        if v>best[0]: best=(v,order[i0+idx[0]],order[j0+idx[1]])
print(f"最高 {''.join(combos[best[1]])}（第1期） + {''.join(combos[best[2]])}（第2期） = {best[0]:.2f}%")
print(f"（同组最优 {BASE:.2f}%，提升 {best[0]-BASE:+.2f} 点）")

print("\n=== 方向2：组内条件切换（第1期空→第2期换组合）===")
results=[]
for i in order[:30]:
    oi=okmat[i]
    for j in order[:30]:
        oj=okmat[j]
        # 第1期用 i，若第1期空则第2期用 j，否则第2期仍用 i
        hit=0
        for a,b in zip(pa,pb):
            hit += 1 if (oi[a] or (oi[a]==False and oj[b]) or (oi[a] and oi[b])) else 0
        results.append((hit/G*100,i,j))
    break
# 用 numpy 高效算
oi=okmat[order][:,pa]        # 120 x 1224
# 规则：第1期用 X；第1期空时第2期用 Y；第1期中时第2期用 X
X1=oi[:,None,:]                       # 120,1,1224
rest=okmat[order][:,pb]               # 120,1224
Y2=rest[None,:,:]                     # 1,120,1224
res=np.where(X1, okmat[order][:,pb][:,None,:].repeat(1,1,1) if False else True, True)
# 直接写清楚
xo=okmat[order][:,pa][:,None,:]       # X 第1期结果
xx=okmat[order][:,pb][None,:,:]       # X 第2期结果
yy=okmat[order][:,pb][None,:,:]       # Y 第2期结果
grp = xo | np.where(xo, xx, yy)
rate2 = grp.mean(axis=2)*100
idx=np.unravel_index(rate2.argmax(),rate2.shape)
print(f"规则版最高：第1期 {''.join(combos[order[idx[0]]])} / 第2期换 {''.join(combos[order[idx[1]]])} = {rate2[idx]*100:.2f}%")
print(f"（同组最优 {BASE:.2f}%，提升 {rate2.max()-BASE:+.2f} 点）")

print("\n=== 方向3：动态选肖（只用当期之前的信息）===")
def eval_per_series(ok):
    return two_rate(ok)
# 3a 热号：最近 N 期出现最多的 6 肖
for N in (20,30,50,80,120,200,300,500):
    ok=np.zeros(n,bool)
    for i in range(n):
        h=zs[max(0,i-N):i]
        if len(h)<12: ok[i]=False; continue
        cnt=np.bincount(h,minlength=12)
        top=np.argsort(-cnt)[:6]; ok[i]=zs[i] in top
    print(f"  热号 N={N:>3}: 单期{ok.mean()*100:5.2f}%  两期{eval_per_series(ok):5.2f}%")
# 3b 冷号：遗漏最久的 6 肖
ok=np.zeros(n,bool)
last=np.full(12,-1)
for i in range(n):
    if i>=12:
        miss=np.where(last<0, 10**6, i-last)
        sel=np.argsort(-miss)[:6]; ok[i]=zs[i] in sel
    last[zs[i]]=i
print(f"  冷号(遗漏最久6肖): 单期{ok.mean()*100:5.2f}%  两期{eval_per_series(ok):5.2f}%")
# 3c 3热+3冷
for N in (50,120,300):
    ok=np.zeros(n,bool); last=np.full(12,-1)
    for i in range(n):
        if i>=12 and i>=N:
            h=zs[i-N:i]; cnt=np.bincount(h,minlength=12)
            hot=list(np.argsort(-cnt)[:3])
            miss=np.where(last<0,10**6,i-last)
            cold=[x for x in np.argsort(-miss) if x not in hot][:3]
            sel=set(hot+cold); ok[i]=zs[i] in sel
        last[zs[i]]=i
    print(f"  3热3冷 N={N}: 单期{ok.mean()*100:5.2f}%  两期{eval_per_series(ok):5.2f}%")
# 3d 上期特肖右邻6肖
ok=np.zeros(n,bool)
for i in range(1,n):
    anchor=zs[i-1]; sel=[(anchor+t)%12 for t in range(6)]; ok[i]=zs[i] in sel
print(f"  上期特肖右邻6肖: 单期{ok[1:].mean()*100:5.2f}%  两期{eval_per_series(ok):5.2f}%")

print("\n=== 方向4：组内相关性（第1期空 vs 中 对第2期的影响）===")
oi=okmat[best_i]
first_empty=(~oi[pa]); second_hit=oi[pb]
p_second=second_hit.mean()
p_after_empty=second_hit[first_empty].mean()
p_after_hit=second_hit[~first_empty].mean()
print(f"  第2期总命中 {p_second*100:.2f}%")
print(f"  第1期空后第2期 {p_after_empty*100:.2f}%  (n={first_empty.sum()})")
print(f"  第1期中后第2期 {p_after_hit*100:.2f}%  (n={(~first_empty).sum()})")
se=math.sqrt(p_second*(1-p_second)/first_empty.sum())
print(f"  差异 z={(p_after_empty-p_second)/se:+.2f}")
