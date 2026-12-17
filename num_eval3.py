# -*- coding: utf-8 -*-
"""数字模型 ablate + 真实走查（每 50 期重训）+ 定稿推荐"""
import json, math
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

names=['近10期次数','近30期次数','近80期次数','遗漏期数','一阶转移概率','指数衰减热度',
       '与上期距离核','与上上期距离核','同尾覆盖','同012路占比','同单双占比','同大小占比']
pure_num=[6,7,8,9,10,11]        # 纯号码空间
cycle  =[0,1,2,3,4,5]           # 生肖频次/转移/遗漏
periods=sorted(set(T.tolist()))

def build(kind, cols):
    if kind=='LR': m=make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000,C=0.5))
    else: m=GradientBoostingClassifier(n_estimators=160,max_depth=3,learning_rate=0.05,
                                       subsample=0.8,random_state=7)
    return m

def picks(m, Xm, tm):
    pr=m.predict_proba(Xm)[:,1]; out=[]
    for t in sorted(set(tm.tolist())):
        idx=np.where(tm==t)[0]
        out.append((t,int(np.argmax(pr[idx]))))
    return out

def stat(pk):
    n=len(pk); h=sum(1 for t,p in pk if p==IX[zods[t]])
    ep=float(np.mean([P[t,p] for t,p in pk]))
    ret=float(np.mean([(46.0/NC[t,p]-1.0) if p==IX[zods[t]] else -1.0 for t,p in pk]))
    z=(h/n-ep)*math.sqrt(n/(ep*(1-ep)))
    return n,h,h/n,ep,z,ret

cut=periods[int(len(periods)*0.6)]
print('=== 特征组消融（训练 30-%d，测试 %d-%d）==='%(cut-1,cut,periods[-1]))
for label,cols in [('纯号码空间',pure_num),('生肖周期量',cycle),('全部合并',list(range(12)))]:
    Xs=X[:,cols]
    for kind in ['LR','GBDT']:
        m=build(kind,cols); m.fit(Xs[T<cut],y[T<cut])
        n,h,hit,ep,z,ret=stat(picks(m,Xs[T>=cut],T[T>=cut]))
        print('  %-6s %-5s n=%d 命中%.2f%% 应有%.2f%% z=%+.2f 每元%+.2f%%'%(label,kind,n,100*hit,100*ep,z,100*ret))

print('\n=== 真实走查：每 50 期用当时全部历史重训，从第 %d 期起逐期出单肖 ==='%759)
start=759
res={}
for kind in ['LR','GBDT']:
    pkall=[]
    for lo in range(start, periods[-1]+1, 50):
        hi=min(lo+49, periods[-1])
        trm=T<lo; tem=(T>=lo)&(T<=hi)
        m=build(kind,None); m.fit(X[trm],y[trm])
        pkall+=picks(m,X[tem],T[tem])
    res[kind]=pkall
    n,h,hit,ep,z,ret=stat(pkall)
    print('  %-5s n=%d 命中%d = %.2f%%  应有%.2f%%  z=%+.2f  每元%+.2f%%  (超额%+.2f point)'%
          (kind,n,h,100*hit,100*ep,z,100*ret,100*(hit-ep)))

# 分段看 GBDT 走查
pk=res['GBDT']
print('\n  GBDT 走查分段：')
edges=[759,1100,1500,1900,2200,2461]
for a,b in zip(edges,edges[1:]):
    sub=[p for p in pk if a<=p[0]<b]
    if not sub: continue
    n,h,hit,ep,z,ret=stat(sub)
    print('    %d-%d  n=%d 命中%.2f%% z=%+.2f 每元%+.2f%%'%(a,b-1,n,100*hit,z,100*ret))

# 随机对照
rng=np.random.default_rng(11)
def rand_pick(t):
    return IX[zods[t]] if False else None
nul=[]
tt=range(start,periods[-1]+1)
for it in range(200):
    pk_=[(t, int(np.argmax(rng.random(12)*np.array([P[t,i] for i in range(12)]))) ) for t in tt]
    nul.append(stat(pk_)[2])
nul=np.array(nul)
print('\n  随机按码数加权挑肖 200 次：中位 %.2f%%  95%%分位 %.2f%%  最好 %.2f%%'%
      (100*np.median(nul),100*np.percentile(nul,95),100*nul.max()))
for kind in ['LR','GBDT']:
    hit=stat(res[kind])[2]
    print('  %-5s 走查命中 %.2f%% → 百分位 %.1f%%'%(kind,100*hit,100*(nul<hit).mean()))

json.dump({'walk':{k:[[t,p] for t,p in v] for k,v in res.items()},
           'nul':[float(x) for x in nul]}, open('num_walk.json','w'))
print('\n已写 num_walk.json')
