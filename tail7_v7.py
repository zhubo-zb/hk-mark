# -*- coding: utf-8 -*-
"""7尾 v7：分块稳健性比较（6 块）+ 权重网格，全部滚动无前视"""
import json, numpy as np, itertools
dr=json.load(open('ao_draws.json',encoding='utf-8')); dr.sort(key=lambda r:(r['date'],r['period']))
M={k:json.load(open(f,encoding='utf-8')) for k,f in (('38','m38_auto.json'),('28','m28_auto.json'),('24','m24_auto.json'))}
N=len(M['38']['hist']); a=dr[-N:]
tails=np.array([int(M['38']['hist'][i][2])%10 for i in range(N)])
C={k:np.zeros((N,10)) for k in M}
for k in M:
    for i in range(N):
        for v in M[k]['hist'][i][3].split(): C[k][i][int(v)%10]+=1
CN={k:C[k]/C[k].max(axis=1,keepdims=True) for k in M}
# 尾模型概率（10 特征逻辑回归，300 窗/100 期重训）
pms=[[int(n)%10 for n in r['nums']] for r in a]
def feats(i):
    F=np.zeros((10,10)); lt=tails[i-1]
    for t in range(10):
        gap=next((k for k in range(1,60) if i-k<0 or tails[i-k]==t),60)
        F[t]=[np.mean(tails[max(0,i-20):i]==t),np.mean(tails[max(0,i-50):i]==t),np.mean(tails[max(0,i-100):i]==t),
              min(gap,40)/40.0,sum(r.count(t) for r in pms[max(0,i-20):i])/120.0,sum(r.count(t) for r in pms[max(0,i-50):i])/300.0,
              (sum(1 for k in range(1,i) if tails[k-1]==lt and tails[k]==t)+2)/(sum(1 for k in range(1,i) if tails[k-1]==lt)+20)*10,
              float(min(abs(t-lt),10-abs(t-lt))==1), float(t==(int(a[i-1]['nums'][0])+int(a[i-1]['nums'][1]))%10), 0.0]
    return F
def fit(a0,b,l2=0.03,iters=350,lr=0.4):
    X=np.concatenate([feats(k) for k in range(a0,b)])
    Y=np.array([1.0 if tails[k]==t else 0.0 for k in range(a0,b) for t in range(10)])
    w=np.zeros(10)
    for _ in range(iters):
        p=1/(1+np.exp(-X@w)); w-=lr*(X.T@(p-Y)/len(X)+l2*w)
    return w
P=np.zeros((N,10)); w=None
for i in range(300,N):
    if i==300 or i%100==0: w=fit(max(0,i-300),i)
    P[i]=1/(1+np.exp(-(feats(i)@w)))
print('就绪 N=%d'%N)
BLO=[(300+round(k*(N-300)/6), 300+round((k+1)*(N-300)/6)) for k in range(6)]
def ev(f):
    return [sum(1 for i in range(b1,b2) if tails[i] in set(np.argsort(-f(i), kind='stable')[:7].tolist()))/(b2-b1) for b1,b2 in BLO]
def line(name,f):
    r=ev(f); print('%-26s 均值 %5.2f%% | 块 %s'%(name, np.mean(r)*100, ' '.join('%.1f'%(x*100) for x in r)))
    return np.mean(r)
print('\n--- 候选对比（6 块，第 300 期之后）---')
line('锚尾(页面上)',  lambda i: np.array([1.0 if abs(t-(int(a[i-1]['nums'][0])+int(a[i-1]['nums'][1]))%10)<=3 or t==(int(a[i-1]['nums'][0])+int(a[i-1]['nums'][1]))%10 else 0 for t in range(10)]))
line('38池密度',       lambda i: CN['38'][i])
line('28池密度',       lambda i: CN['28'][i])
line('24池密度',       lambda i: CN['24'][i])
line('24+0.5P',       lambda i: CN['24'][i]+0.5*P[i])
line('24+0.15P',      lambda i: CN['24'][i]+0.15*P[i])
line('24+0.5·28',     lambda i: CN['24'][i]+0.5*CN['28'][i])
line('24+0.5·28+0.3P',lambda i: CN['24'][i]+0.5*CN['28'][i]+0.3*P[i])
line('24+0.3·38+0.4P',lambda i: CN['24'][i]+0.3*CN['38'][i]+0.4*P[i])
line('24-0.5·(38-24)',lambda i: CN['24'][i]-0.5*(CN['38'][i]-CN['24'][i]))
line('24原码数+P',    lambda i: C['24'][i]*0.25+0.25*P[i])
print('\n--- 网格（按块均值选优）---')
best=None
for w24,w28,w38,lam in itertools.product([1.0],[0,0.3,0.6,1.0],[0,0.3,0.6],[0,0.15,0.3,0.5,0.8]):
    f=lambda i,w24=w24,w28=w28,w38=w38,lam=lam: w24*CN['24'][i]+w28*CN['28'][i]+w38*CN['38'][i]+lam*P[i]
    r=np.mean(ev(f))
    if best is None or r>best[0]: best=(r,(w24,w28,w38,lam))
print('最优权重 %s 块均值 %.2f%%'%(best[1],best[0]*100))
f=lambda i: best[1][0]*CN['24'][i]+best[1][1]*CN['28'][i]+best[1][2]*CN['38'][i]+best[1][3]*P[i]
h=sum(1 for i in range(300,N) if tails[i] in set(np.argsort(-f(i),kind='stable')[:7].tolist()))
print('全窗口 %.2f%% (%d/%d)'%(h*100.0/(N-300),h,N-300))
hh=sum(1 for i in range(1814,N) if tails[i] in set(np.argsort(-f(i),kind='stable')[:7].tolist()))
print('留出 1814~%d %.2f%% (%d/350)'%(N,hh*100.0/350,hh))
