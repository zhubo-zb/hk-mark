# -*- coding: utf-8 -*-
"""在 gen38m 手工打分之上，用梯度提升做 49 候选重排序；走查训练/测试"""
import json, numpy as np
from collections import defaultdict
from sklearn.ensemble import HistGradientBoostingClassifier

RAW=json.load(open('/tmp/dump38.json'))
RAW.sort(key=lambda r:(r['d'], r['p']))
# 分组成期
groups=[]; cur=[]; key=None
for r in RAW:
    k=(r['d'],r['p'])
    if k!=key:
        if cur: groups.append(cur)
        cur=[]; key=k
    cur.append(r)
if cur: groups.append(cur)
N=len(groups)
# 去掉待开期（最后一组无标签）
groups=groups[:-1]
N=len(groups)
print('期数',N,'每期候选', len(groups[0]))

def feat(r):
    return [r['sc'], r['rk'], r['tail'], r['zod'], r['seg'], min(r['tq'],8), min(r['zq'],8),
            r['qv'], min(r['d0'],12), min(r['dh'],12), r['last'], r['pn'], r['hkn'],
            r['c']%10, r['c']//10, r['pos']]

X=np.array([feat(r) for g in groups for r in g], dtype=np.float32)
Y=np.array([r['hit'] for g in groups for r in g], dtype=np.int8)
BASE=np.array([[r['pool'] for r in g] for g in groups])
HIT=np.array([[r['hit'] for r in g] for g in groups])
POOL_SEL={gi:set(np.where(BASE[gi]==1)[0].tolist()) for gi in range(N)}
IDX=np.zeros(N+1,dtype=int)
for i,g in enumerate(groups): IDX[i+1]=IDX[i]+len(g)

def rate(sel, a0=300, a1=None):
    a1=a1 or N
    h=0
    for gi in range(a0,a1):
        if HIT[gi][sorted(sel[gi])].sum()>0: h+=1
    return h*100.0/(a1-a0)

def topk(prob, k=38):
    sel={}
    for gi in range(N):
        p=prob[IDX[gi]:IDX[gi+1]]
        sel[gi]=set(np.argsort(-p)[:k].tolist())
    return sel

print('基线（现产 38 池）', '%.2f'%rate(POOL_SEL))
# 走查
blocks=[(300,500),(500,700),(700,900),(900,1100),(1100,1300),(1300,1500),(1500,1700),(1700,1900),(1900,2100),(2100,N)]
tot=0; cnt=0
for a,b in blocks:
    tr_end=IDX[a]
    clf=HistGradientBoostingClassifier(max_iter=120, learning_rate=0.06, max_depth=6,
                                       min_samples_leaf=40, l2_regularization=1.0, random_state=0)
    clf.fit(X[:tr_end], Y[:tr_end])
    p=clf.predict_proba(X[IDX[a]:IDX[b]])[:,1]
    sel={}
    off=IDX[a]
    for gi in range(a,b):
        pp=p[IDX[gi]-off:IDX[gi+1]-off]
        sel[gi]=set(np.argsort(-pp)[:38].tolist())
    h=sum(1 for gi in range(a,b) if HIT[gi][list(sel[gi])].sum()>0)
    r=h*100.0/(b-a); tot+=r*(b-a); cnt+=b-a
    base=sum(1 for gi in range(a,b) if HIT[gi][sorted(POOL_SEL[gi])].sum()>0)*100.0/(b-a)
    print(' %4d-%4d GBDT %.2f  现产 %.2f  差 %+.2f'%(a,b,r,base,r-base))
print('走查加权：GBDT %.2f  现产 %.2f'%(tot/cnt, rate(POOL_SEL,300,N)))
