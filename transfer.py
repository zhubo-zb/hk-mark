# -*- coding: utf-8 -*-
"""跨市场迁移：在 A 盘训练，拿到 B 盘直接打分（B 盘只用自己历史特征）"""
import json
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']; OI={z:i for i,z in enumerate(ORDER)}
def load(fn):
    d=json.load(open(fn))['draws']
    Z=np.array([OI[r['zodiac'][-1]] for r in d]); SP=np.array([int(r['special']) for r in d]); DS=[r['date'] for r in d]
    return Z,SP,DS
def feats(Z,SP):
    N=len(Z); F=np.zeros((N,12,10))
    c=np.zeros((N+1,12)); np.add.at(c,(np.arange(1,N+1),Z),1); c=np.cumsum(c,axis=0)
    idx=np.arange(N)
    for j,w in enumerate((5,10,20,50,100)):
        lo=np.clip(idx-w,0,None); F[:,:,j]=c[idx]-c[lo]
    # gap
    pos=np.where(Z[:,None]==np.arange(12)[None,:],idx[:,None],-1)
    acc=np.maximum.accumulate(pos,axis=0); last=np.vstack([np.full((1,12),-1),acc[:-1]])
    F[:,:,5]=np.clip(idx[:,None]-1-last,0,150)
    lo=np.clip(idx-20,0,None); lo2=np.clip(idx-40,0,None)
    F[:,:,6]=(c[idx]-c[lo])-(c[lo]-c[lo2])
    one=np.eye(12); F[1:, :,7]=one[Z[:-1]]; F[2:, :,8]=one[Z[:-2]]
    # 转移率
    cnt=np.zeros((13,12)); prv=-1; TF=np.zeros((N,12))
    for t in range(N):
        if prv>=0:
            r=cnt[prv]; TF[t]=r/(r.sum()+1.0); cnt[prv,Z[t]]+=1
        prv=Z[t]
    F[:,:,9]=TF
    return F
def make_xy(F,Z,start):
    X=[];y=[];T=[]
    for t in range(start,len(Z)):
        for i in range(12):
            X.append(F[t,i]); y.append(1 if i==Z[t] else 0); T.append(t)
    return np.array(X),np.array(y),np.array(T)
def fit(X,y):
    m=make_pipeline(StandardScaler(),LogisticRegression(max_iter=3000,C=0.5))
    m.fit(X,y); return m
def ev(model,F,Z,start,tag):
    hit=0;n=0
    for t in range(start,len(Z)):
        p=model.predict_proba(F[t])[:,1]
        sel=set(np.argsort(-p)[:9])
        hit+= (Z[t] in sel); n+=1
    print('%-46s 中%6.2f%% (%d期)'%(tag,100*hit/n,n))
    return hit/n,n
def train_market(Z,SP,ms=80):
    F=feats(Z,SP); X,y,T=make_xy(F,Z,ms); m=fit(X,y); return m,F
res={}
Z1,S1,D1=load('mo_hist.json'); Z2,S2,D2=load('hk_hist.json')
print('澳彩 %d 期 %s~%s | 港彩 %d 期 %s~%s'%(len(Z1),D1[0],D1[-1],len(Z2),D2[0],D2[-1]))
m1,F1=train_market(Z1,S1); m2,F2=train_market(Z2,S2)
res['mo_in']=ev(m1,F1,Z1,200,'澳彩：澳彩模型（自身）')
res['mo2hk']=ev(m1,F2,Z2,120,'港彩：用澳彩训练的模型（纯样本外）')
res['hk_in']=ev(m2,F2,Z2,120,'港彩：港彩模型（自身）')
res['hk2mo']=ev(m2,F1,Z1,200,'澳彩：用港彩训练的模型（纯样本外）')
# 并表
Xa,ya,_=make_xy(F1,Z1,200); Xb,yb,_=make_xy(F2,Z2,120)
Xp=np.vstack([Xa,Xb]); yp=np.concatenate([ya,yb]); mp=fit(Xp,yp)
res['pool_mo']=ev(mp,F1,Z1,200,'并表模型 → 澳彩')
res['pool_hk']=ev(mp,F2,Z2,120,'并表模型 → 港彩')
json.dump({k:{'rate':v[0],'n':v[1]} for k,v in res.items()},open('transfer.json','w'),ensure_ascii=False)
