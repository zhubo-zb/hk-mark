# -*- coding: utf-8 -*-
"""纯号码空间模型：49 个号各自打分 → 号码概率 → 汇总到生肖"""
import json, math
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

NF=12
pref49=np.zeros((50,N+1))
for t in range(N):
    pref49[:,t+1]=pref49[:,t]; pref49[nums[t]][t+1]+=1
last49=[-999]*50; lastz=[-999]*12
# 逐期累积特征
def feats(t, dec49, decz, tailcnt, c012, par, siz):
    ln=nums[t-1]; F=np.zeros((49,NF))
    for n in range(1,50):
        gap=min(t-1-last49[n],120) if last49[n]>=0 else 120
        c20=pref49[n][t]-pref49[n][max(0,t-20)]
        c60=pref49[n][t]-pref49[n][max(0,t-60)]
        c150=pref49[n][t]-pref49[n][max(0,t-150)]
        F[n-1]=[gap,c20,c60,c150,dec49[n],1.0/(1.0+abs(n-ln)),
                tailcnt[n%10],c012[n%3],par[n%2],siz[1 if n>24 else 0],
                decz[IX[zod(n,lys[t])]], n/49.0]
    return F

dec49=np.zeros(50); decz=np.zeros(12)
tailcnt=np.zeros(10); c012=np.zeros(3); par=np.zeros(2); siz=np.zeros(2)
for t in range(1,30):
    n=nums[t]
    dec49*=math.exp(-1/15); dec49[n]+=1
    decz*=math.exp(-1/12); decz[IX[zods[t]]]+=1
    tailcnt*=math.exp(-1/30); tailcnt[n%10]+=1
    c012*=math.exp(-1/30); c012[n%3]+=1
    par*=math.exp(-1/30); par[n%2]+=1
    siz*=math.exp(-1/30); siz[1 if n>24 else 0]+=1
    last49[n]=t; lastz[IX[zods[t]]]=t

Xl=[]; yl=[]; Tl=[]
for t in range(30,N):
    F=feats(t,dec49,decz,tailcnt,c012,par,siz)
    for i in range(49):
        Xl.append(F[i]); yl.append(1 if i+1==nums[t] else 0); Tl.append(t)
    n=nums[t]
    dec49*=math.exp(-1/15); dec49[n]+=1
    decz*=math.exp(-1/12); decz[IX[zods[t]]]+=1
    tailcnt*=math.exp(-1/30); tailcnt[n%10]+=1
    c012*=math.exp(-1/30); c012[n%3]+=1
    par*=math.exp(-1/30); par[n%2]+=1
    siz*=math.exp(-1/30); siz[1 if n>24 else 0]+=1
    last49[n]=t

X=np.array(Xl); y=np.array(yl); T=np.array(Tl)
print('49 类样本', X.shape)
cut=1487
m=make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000,C=0.3))
m.fit(X[T<cut],y[T<cut])
pr=m.predict_proba(X[T>=cut])[:,1]

def ev(mode):
    tt=T[T>=cut]; hits=[]; rets=[]; eps=[]
    for t in sorted(set(tt.tolist())):
        idx=np.where(tt==t)[0]
        s=pr[idx]                      # 49 个号的分
        if mode=='num':
            top=int(np.argmax(s))+1
            pz=IX[zod(top,lys[t])]
        else:
            zs=np.zeros(12)
            for n_ in range(1,50): zs[IX[zod(n_,lys[t])]]+=s[n_-1]
            pz=int(np.argmax(zs))
        tr=IX[zods[t]]
        hits.append(1 if pz==tr else 0)
        rets.append(46.0/NC[t,pz]-1.0 if pz==tr else -1.0)
        eps.append(P[t,pz])
    hits=np.array(hits); rets=np.array(rets); eps=np.array(eps)
    n=len(hits); ep=float(eps.mean())
    z=(hits.mean()-ep)*math.sqrt(n/(ep*(1-ep)))
    return hits.mean(), rets.mean(), n, ep, z

for mode in ['num','sum']:
    hit,ret,n,ep,z=ev(mode)
    print('  %-4s 命中 %.2f%%  应有%.2f%%  z=%+.2f  每元 %+.2f%%  n=%d'%(mode,100*hit,100*ep,z,100*ret,n))
json.dump({m:ev(m) for m in ['num','sum']},open('num49.json','w'),ensure_ascii=False)

