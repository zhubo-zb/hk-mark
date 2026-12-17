# -*- coding: utf-8 -*-
"""码级模型：直接给 49 个号码打分，再按生肖汇总取 9 肖"""
import json, collections
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
N=len(rows); CMc=[codes_map(l) for l in lys]; ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
Pr=np.load('pr_cache.npz')['Pr']; POK=np.load('pr_cache.npz')['ok']
Z=np.array([ORDER.index(z) for z in zods]); NUM=np.array(nums)
RED={1,2,7,8,12,13,18,19,23,24,29,30,34,35,40,45,46}
BLUE={3,4,9,10,14,15,20,25,26,31,36,37,41,42,47,48}
def colv(n): return 0 if n in RED else (1 if n in BLUE else 2)
def segv(n): return (n-1)//7
def sumv(n): return sum(int(c) for c in str(n))
# 累计出现
C=np.zeros((N+1,50))
for t in range(N):
    C[t+1]=C[t]; C[t+1,NUM[t]]+=1
last=np.full(50,-1)
GAP=np.zeros((N,50))
for t in range(N):
    GAP[t]=np.where(last<0,120,np.minimum(t-1-last,120))
    last[NUM[t]]=t
FE=np.zeros((N,50,16))
WS=[5,10,20,30,60,100]
for t in range(N):
    for j,w in enumerate(WS):
        FE[t,:,j]=C[t]-C[max(0,t-w)]
    FE[t,:,6]=GAP[t]
    if t:
        ln=int(NUM[t-1]); ln2=int(NUM[t-2]) if t>1 else ln
        h10=NUM[max(0,t-10):t]; h20=NUM[max(0,t-20):t]; h14=NUM[max(0,t-14):t]
        tc=collections.Counter(int(x)%10 for x in h10); cc=collections.Counter(colv(int(x)) for x in h10)
        sc=collections.Counter(segv(int(x)) for x in h14); mc=collections.Counter(sumv(int(x))%10 for x in h10)
        hot=set([k for k,_ in tc.most_common(3)]); hcol=set([k for k,_ in cc.most_common(2)])
        hseg=set([k for k,_ in sc.most_common(2)]); hsum=set([k for k,_ in mc.most_common(3)])
        for n in range(1,50):
            FE[t,n,7]=1.0 if (n%10) in hot else 0.0
            FE[t,n,8]=1.0 if colv(n) in hcol else 0.0
            FE[t,n,9]=1.0 if segv(n) in hseg else 0.0
            FE[t,n,10]=1.0 if sumv(n)%10 in hsum else 0.0
            FE[t,n,11]=1.0/(1.0+abs(ln-n))
            FE[t,n,12]=1.0/(1.0+abs(ln2-n))
            FE[t,n,13]=1.0 if (n%2)==(ln%2) else 0.0
            FE[t,n,14]=1.0 if (n>24)==(ln>24) else 0.0
            FE[t,n,15]=1.0 if (n%3)==(ln%3) else 0.0
Xs=[];ys=[];Ts=[]
for t in range(60,N):
    truth=int(NUM[t])
    for n in range(1,50):
        Xs.append(FE[t,n]); ys.append(1 if n==truth else 0); Ts.append(t)
X=np.array(Xs);Y=np.array(ys);T=np.array(Ts)
print('码级样本',X.shape)
PC=np.zeros((N,50)); OK=np.zeros(N,bool)
a=300
while a<N:
    hi=min(a+40,N); tr=T<a; te=(T>=a)&(T<hi)
    if tr.sum()>=4000 and te.sum()>0:
        m=make_pipeline(StandardScaler(),LogisticRegression(max_iter=2000,C=0.3))
        m.fit(X[tr],Y[tr]); pr=m.predict_proba(X[te])[:,1]
        for t in sorted(set(T[te].tolist())): PC[t,1:]=pr[np.where(T[te]==t)[0]]
        OK[sorted(set(T[te].tolist()))]=True
    a+=40
print('覆盖',OK.sum())
def zscore(t):
    s=np.zeros(12)
    for i,z in enumerate(ORDER):
        s[i]=PC[t][CMc[t][z]].sum()
    return s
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
    print('%-30s 中%5.2f%% 均%4.1f码 每元%+6.2f%% 最长连错%d 保本%.2f%%'
          %(tag,100*hits/n,nc/n,100*ret/n,mx,100*nc/n/46))
    return dict(rate=hits/n,nc=nc/n,ret=ret/n,mx=mx,n=n,be=(nc/n)/46)
out={}
out['code']=ev(lambda t:list(np.argsort(-zscore(t))[:9]),'码级 9 肖')
def mix(t,w=50):
    r1=np.argsort(hot(w,t)); r2=np.argsort(-(zscore(t)+Pr[t]))
    k1={int(z):i for i,z in enumerate(r1)}; k2={int(z):i for i,z in enumerate(r2)}
    return sorted(range(12),key=lambda z:k1[z]+k2[z])[:9]
out['mix50']=ev(mix,'码级+LR+冷50')
out['mix30']=ev(lambda t:(lambda r1,r2,k1,k2:sorted(range(12),key=lambda z:k1[z]+k2[z])[:9])(
    np.argsort(hot(30,t)),np.argsort(-(zscore(t)+Pr[t])),
    {int(z):i for i,z in enumerate(np.argsort(hot(30,t)))},{int(z):i for i,z in enumerate(np.argsort(-(zscore(t)+Pr[t])))}),'码级+LR+冷30')
json.dump(out,open('exp_code.json','w'),ensure_ascii=False)
np.save('PC.npy',PC)
