# -*- coding: utf-8 -*-
"""LR(24 特征) 走查 + 与冷50 融合；顺带看看能不能破 79.57% 保本线"""
import json
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
N=len(rows); CMc=[codes_map(l) for l in lys]; ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
Z=np.array([ORDER.index(z) for z in zods]); NUM=np.array(nums)
FEAT=np.load('FEAT24.npy'); Pr=np.load('pr_cache.npz')['Pr']
Xs=[];ys=[];Ts=[]
for t in range(60,N):
    truth=Z[t]
    for i in range(12):
        Xs.append(FEAT[t,i]); ys.append(1 if i==truth else 0); Ts.append(t)
X=np.array(Xs);Y=np.array(ys);T=np.array(Ts)
P24=np.zeros((N,12)); OK=np.zeros(N,bool)
a=300
while a<N:
    hi=min(a+40,N); tr=T<a; te=(T>=a)&(T<hi)
    if tr.sum()>=2000 and te.sum()>0:
        m=make_pipeline(StandardScaler(),LogisticRegression(max_iter=4000,C=0.5))
        m.fit(X[tr],Y[tr]); pr=m.predict_proba(X[te])[:,1]
        for t in sorted(set(T[te].tolist())): P24[t]=pr[np.where(T[te]==t)[0]]
        OK[sorted(set(T[te].tolist()))]=True
    a+=40
print('LR24 覆盖',OK.sum())
def hot(w,t):
    s=np.zeros(12)
    for z in Z[max(0,t-w):t]: s[z]+=1
    return s
def ev(sel,tag):
    hits=0;n=0;nc=0;ret=0.0;mx=0;c=0
    for t in range(100,N):
        if not OK[t]: continue
        z=sel(t); codes=sorted(sum([CMc[t][ORDER[i]] for i in z],[]))
        h=NUM[t] in set(codes); nc+=len(codes);n+=1
        if h: hits+=1;ret+=46.0/len(codes)-1.0;c=0
        else: ret-=1.0;c+=1;mx=max(mx,c)
    print('%-30s 中%5.2f%% 均%4.1f码 每元%+6.2f%% 最长连错%d 保本线%.2f%%'
          %(tag,100*hits/n,nc/n,100*ret/n,mx,100*nc/n/46))
    return dict(rate=hits/n,nc=nc/n,ret=ret/n,mx=mx,n=n,be=(nc/n)/46)
def rank_sum(P,w):
    def f(t):
        r1=np.argsort(hot(w,t)); r2=np.argsort(-P[t])
        k1={int(z):i for i,z in enumerate(r1)}; k2={int(z):i for i,z in enumerate(r2)}
        return sorted(range(12),key=lambda z:k1[z]+k2[z])[:9]
    return f
out={}
out['lr24']=ev(lambda t:list(np.argsort(-P24[t])[:9]),'LR24 九肖')
for w in (30,50,60):
    out['lr24c%d'%w]=ev(rank_sum(P24,w),'LR24+冷%d'%w)
# 两个概率平均
out['ens']=ev(lambda t:list(np.argsort(-(P24[t]+Pr[t]))[:9]),'LR24+LR12 概率平均')
out['ens_c50']=ev(lambda t:(lambda r1,r2,k1,k2:sorted(range(12),key=lambda z:k1[z]+k2[z])[:9])(
    np.argsort(hot(50,t)),np.argsort(-(P24[t]+Pr[t]),
    ),{int(z):i for i,z in enumerate(np.argsort(hot(50,t)))},
    {int(z):i for i,z in enumerate(np.argsort(-(P24[t]+Pr[t])))}),'LR24+LR12+冷50')
json.dump(out,open('exp_lr24.json','w'),ensure_ascii=False)
np.save('P24.npy',P24); np.save('OK24.npy',OK)
print('写 exp_lr24.json')
