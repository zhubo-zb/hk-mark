# -*- coding: utf-8 -*-
"""数字模型：分段稳定性 + 每元收益 + 当期推荐"""
import json, math
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

periods=sorted(set(T.tolist()))

def make(kind):
    if kind=='LR': return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000, C=0.5))
    if kind=='GBDT': return GradientBoostingClassifier(n_estimators=160,max_depth=3,
            learning_rate=0.05,subsample=0.8,random_state=7)
    return RandomForestClassifier(n_estimators=300,max_depth=6,min_samples_leaf=40,
                                  random_state=7,n_jobs=-1)

def top1_picks(model, mask):
    tt=T[mask]; pr=model.predict_proba(X[mask])[:,1]
    out=[]
    for t in sorted(set(tt.tolist())):
        idx=np.where(tt==t)[0]
        out.append((t,int(np.argmax(pr[idx]))))
    return out

def stats(picks):
    n=len(picks); hits=sum(1 for t,p in picks if p==IX[zods[t]])
    exp=np.mean([(P[t]**2).sum() for t,_ in picks])
    exp_pick=np.mean([P[t,p] for t,p in picks])   # 按模型实际所选肖的码数算的应有命中
    z=(hits/n-exp_pick)*math.sqrt(n/(exp_pick*(1-exp_pick)))
    z0=(hits/n-exp)*math.sqrt(n/(exp*(1-exp)))
    ret=np.mean([ (46.0/NC[t,p]-1.0) if p==IX[zods[t]] else -1.0 for t,p in picks])
    pickmix={ORDER[i]:sum(1 for _,p in picks if p==i)/n for i in range(12)}
    return dict(n=n,hits=hits,hit=hits/n,exp=float(exp),exp_pick=float(exp_pick),
                z=float(z),z0=float(z0),ret=float(ret),pickmix=pickmix)

# ---- 三段外推（扩展窗口，每段重训） ----
per_seq=sorted(set(T.tolist()))
segs=[]
for frac in [(0.3,0.5),(0.5,0.7),(0.7,0.9),(0.9,1.01)]:
    lo=per_seq[int(len(per_seq)*frac[0])]; hi=per_seq[min(len(per_seq)-1,int(len(per_seq)*frac[1]))]
    segs.append((lo,hi))
print('\n=== 分段样本外（各段独立重训，只用该段之前的全部数据）===')
for lo,hi in segs:
    trm=T<lo; tem=(T>=lo)&(T<=hi)
    line=[]
    for k in ['LR','GBDT','RF']:
        m=make(k); m.fit(X[trm],y[trm])
        s=stats(top1_picks(m,tem))
        line.append('%s %.2f%%(z=%+.1f, 每元%+.2f%%)'%(k,100*s['hit'],s['z'],100*s['ret']))
    print('期 %d-%d (%d期): '%(lo,hi,len(set(T[tem].tolist())))+' | '.join(line))

# ---- 全测试段每元 & 近段 ----
print('\n=== 全测试段 + 最近分段（模型只用前 60%% 训练）===')
trm=T<periods[int(len(periods)*0.6)]
for k in ['LR','GBDT','RF']:
    m=make(k); m.fit(X[trm],y[trm])
    tem=T>=periods[int(len(periods)*0.6)]
    pk=top1_picks(m,tem); s=stats(pk)
    print('%-5s 全段 n=%d 命中%.2f%% 期望%.2f%% z=%+.2f 每元%+.2f%%'%(k,s['n'],100*s['hit'],100*s['exp'],s['z'],100*s['ret']))
    for W_ in [300,200,100]:
        sub=[p for p in pk if p[0]>max(t for t,_ in pk)-W_]
        ss=stats(sub); print('      最近%3d期 命中%.2f%% z=%+.2f 每元%+.2f%%'%(W_,100*ss['hit'],ss['z'],100*ss['ret']))

# ---- 特征重要度（GBDT） ----
names=['近10期次数','近30期次数','近80期次数','遗漏期数','一阶转移概率','指数衰减热度',
       '与上期特码距离核','与上上期距离核','同尾覆盖','同012路占比','同单双占比','同大小占比']
gm=make('GBDT'); gm.fit(X[trm],y[trm])
imp=gm.feature_importances_
print('\n=== GBDT 特征重要度 ===')
for i in np.argsort(-imp): print('  %-14s %.3f'%(names[i],imp[i]))

# ---- 当期预测：用全部数据重训 ----
dec=np.zeros(12); trans=np.zeros((12,12)); lastseen=[-1]*12
for t in range(1,N):
    z=IX[zods[t]]; trans[IX[zods[t-1]]][z]+=1
    dec=dec*math.exp(-1/12.0); dec[z]+=1; lastseen[z]=t
Fnext=feat(N,dec,trans,lastseen,cm=CM[N-1])
Xall=X; yall=y
models={}
print('\n=== 下一期（%s 第 %d 期）预测 ==='%('2026-12-13', per[-1]+1))
rank_sum=np.zeros(12)
for k in ['LR','GBDT','RF']:
    m=make(k); m.fit(Xall,yall)
    p=m.predict_proba(Fnext)[:,1]
    models[k]=p
    rank_sum+=p/p.sum()
    top=np.argsort(-p)[:3]
    print('  %-5s '%k + ' '.join('%s %.1f%%'%(ORDER[i],100*p[i]) for i in top))
ens=rank_sum/3
o=np.argsort(-ens)
print('  集成   ' + ' | '.join('%s %d码 %s'%(ORDER[i],int(NC[N-1,i]),' '.join('%02d'%x for x in CM[N-1][ORDER[i]])) for i in o[:3]))
print('\n12 肖完整打分：')
for i in o: print('  %s 码%d 当期次数%d 遗漏%d → %.2f%%'%(ORDER[i],int(NC[N-1,i]),
      int(pref[i][N]), min(N-1-lastseen[i],99) if lastseen[i]>=0 else 99, 100*ens[i]))
json.dump({'ens':[float(x) for x in ens],'order':ORDER,
           'next':{'date':'2026-12-13','period':per[-1]+1},
           'last':{'period':per[-1],'date':dates[-1],'num':nums[-1],'zod':zods[-1]},
           'codes':{ORDER[i]:CM[N-1][ORDER[i]] for i in range(12)},
           'models':{k:[float(x) for x in v] for k,v in models.items()},
           'imp':{names[i]:float(imp[i]) for i in range(12)}},
          open('num_next.json','w'),ensure_ascii=False)
print('\n已写 num_next.json')
