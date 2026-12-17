# -*- coding: utf-8 -*-
"""港彩走查（逐段训练）+ 港彩冷热网格，与澳彩同口径"""
import json
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
exec(open('transfer.py').read().split("res={}")[0])
Z1,S1,D1=load('mo_hist.json'); Z2,S2,D2=load('hk_hist.json')
F2=feats(Z2,S2); F1=feats(Z1,S1)
def walk(F,Z,start=120,anchor=80,step=20,tag=''):
    X,y,T=make_xy(F,Z,60)
    P=np.zeros((len(Z),12)); OK=np.zeros(len(Z),bool)
    a=anchor
    while a<len(Z):
        hi=min(a+step,len(Z)); tr=T<a; te=(T>=a)&(T<hi)
        if tr.sum()>2000 and te.sum()>0:
            m=fit(X[tr],y[tr]); pr=m.predict_proba(X[te])[:,1]
            for t in sorted(set(T[te].tolist())): P[t]=pr[np.where(T[te]==t)[0]]
            OK[sorted(set(T[te].tolist()))]=True
        a+=step
    hits=0;n=0
    for t in range(start,len(Z)):
        if not OK[t]: continue
        sel=set(np.argsort(-P[t])[:9]); hits+=(Z[t] in sel); n+=1
    print('%-28s 走查中%6.2f%% (%d期)'%(tag,100*hits/n,n))
    return hits/n,n,P,OK
r={}
r['hk_walk']=walk(F2,Z2,120,80,20,'港彩 LR 走查')[:2]
r['mo_walk']=walk(F1,Z1,200,120,20,'澳彩 LR 走查（同代码）')[:2]
# 港彩冷热网格（同 cross_k 但用 features 计数）
def cold(F,Z,wcol,start=120):
    hits=0;n=0
    for t in range(start,len(Z)):
        s=F[t,:,wcol]; sel=set(np.argsort(s)[:9]); hits+=(Z[t] in sel); n+=1
    return hits/n,n
for wc,w in ((0,5),(1,10),(2,20),(3,50),(4,100)):
    print('港彩 冷%d 九肖 %.2f%%'%(w,100*cold(F2,Z2,wc)[0]))
    print('澳彩 冷%d 九肖 %.2f%%'%(w,100*cold(F1,Z1,200 if False else wc,200)[0]))
json.dump({k:{'rate':v[0],'n':v[1]} for k,v in r.items()},open('transfer2.json','w'),ensure_ascii=False)
