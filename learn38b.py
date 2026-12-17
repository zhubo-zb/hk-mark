# -*- coding: utf-8 -*-
"""GBDT 概率与手工分 sc 混合：走查产概率，再离线扫混合系数 λ"""
import json, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
RAW=json.load(open('/tmp/dump38.json')); RAW.sort(key=lambda r:(r['d'],r['p']))
groups=[]; cur=[]; key=None
for r in RAW:
    k=(r['d'],r['p'])
    if k!=key:
        if cur: groups.append(cur)
        cur=[]; key=k
    cur.append(r)
if cur: groups.append(cur)
groups=groups[:-1]; N=len(groups)
def feat(r):
    return [r['sc'], r['rk'], r['tail'], r['zod'], r['seg'], min(r['tq'],8), min(r['zq'],8),
            r['qv'], min(r['d0'],12), min(r['dh'],12), r['last'], r['pn'], r['hkn'], r['c']%10, r['c']//10, r['pos']]
X=np.array([feat(r) for g in groups for r in g],dtype=np.float32)
Y=np.array([r['hit'] for g in groups for r in g],dtype=np.int8)
SC=np.array([[r['sc'] for r in g] for g in groups],dtype=np.float64)
HIT=np.array([[r['hit'] for r in g] for g in groups],dtype=np.int8)
IDX=np.zeros(N+1,dtype=int)
for i,g in enumerate(groups): IDX[i+1]=IDX[i]+len(g)
blocks=[(300,500),(500,700),(700,900),(900,1100),(1100,1300),(1300,1500),(1500,1700),(1700,1900),(1900,2100),(2100,N)]
PROB=np.full(len(X), np.nan)
for a,b in blocks:
    clf=HistGradientBoostingClassifier(max_iter=120,learning_rate=0.06,max_depth=6,min_samples_leaf=40,l2_regularization=1.0,random_state=0)
    clf.fit(X[:IDX[a]],Y[:IDX[a]])
    PROB[IDX[a]:IDX[b]]=clf.predict_proba(X[IDX[a]:IDX[b]])[:,1]
def sel_rate(fn,a0=300,a1=None):
    a1=a1 or N; h=0
    for gi in range(a0,a1):
        s=fn(gi); idx=np.argsort(-s)[:38]
        if HIT[gi][idx].sum()>0: h+=1
    return h*100.0/(a1-a0)
def zs(v):
    m=v.mean(); d=v.std()+1e-9; return (v-m)/d
def blend(p, lam):
    lp=np.log(np.clip(PROB[IDX[p]:IDX[p+1]],1e-6,1-1e-6)/np.clip(1-PROB[IDX[p]:IDX[p+1]],1e-6,1-1e-6))
    return zs(SC[p]) + lam*zs(lp)
print('λ    全窗   前段   后段')
for lam in (0,0.2,0.4,0.6,0.8,1.0,1.5,2.0):
    f=lambda p,lam=lam: blend(p,lam)
    print('%-4s %6.2f %6.2f %6.2f'%(lam, sel_rate(f), sel_rate(f,300,1082), sel_rate(f,1082,N)))
print('\n基线(现产 m38_auto) 全 89.51 前 89.28 后 89.74')
