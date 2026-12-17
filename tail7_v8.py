# -*- coding: utf-8 -*-
"""7尾 v8：监督排序（池计数+尾模型+港特+动量），滚动重训，6 块评估"""
import json, numpy as np
dr=json.load(open('ao_draws.json',encoding='utf-8')); dr.sort(key=lambda r:(r['date'],r['period']))
M={k:json.load(open(f,encoding='utf-8')) for k,f in (('38','m38_auto.json'),('28','m28_auto.json'),('24','m24_auto.json'))}
hk=sorted(json.load(open('hk_draws.json',encoding='utf-8')), key=lambda r:(r['date'],r['period']))
N=len(M['38']['hist']); a=dr[-N:]
tails=np.array([int(M['38']['hist'][i][2])%10 for i in range(N)])
C={k:np.zeros((N,10)) for k in M}
for k in M:
    for i in range(N):
        for v in M[k]['hist'][i][3].split(): C[k][i][int(v)%10]+=1
# 港特尾按日期对齐（>= 当期日期的港彩最近一期之前）
hkd=[(r['date'],int(r['sp'])%10) for r in hk]
def hk_before(ds):
    best=None
    for d,t in hkd:
        if d<ds: best=t
        else: break
    return best
hkprev=[hk_before(a[i]['date']) for i in range(N)]
pms=[[int(n)%10 for n in r['nums']] for r in a]
def feat(i):
    F=np.zeros((10,13)); lt=tails[i-1]; hn=hkprev[i]
    anc=(int(a[i-1]['nums'][0])+int(a[i-1]['nums'][1]))%10
    for t in range(10):
        gap=next((k for k in range(1,60) if i-k<0 or tails[i-k]==t),60)
        F[t]=[C['24'][i][t]/4.0, C['28'][i][t]/4.0, C['38'][i][t]/4.0,
              np.mean(tails[max(0,i-20):i]==t)*10, np.mean(tails[max(0,i-50):i]==t)*10,
              min(gap,40)/40.0, sum(r.count(t) for r in pms[max(0,i-20):i])/120.0*10,
              float(min(abs(t-lt),10-abs(t-lt))==1), float(t==anc),
              float(t==hn) if hn is not None else 0.0,
              float(min(abs(t-hn),10-abs(t-hn))==1) if hn is not None else 0.0,
              (sum(1 for k in range(1,i) if tails[k-1]==lt and tails[k]==t)+2)/(sum(1 for k in range(1,i) if tails[k-1]==lt)+20)*10,
              float((a[i]['period']%10)==t)]
    return F
D=13
def fit(a0,b,l2=0.05,iters=400,lr=0.3):
    X=np.concatenate([feat(k) for k in range(a0,b)])
    Y=np.array([1.0 if tails[k]==t else 0.0 for k in range(a0,b) for t in range(10)])
    w=np.zeros(D)
    for _ in range(iters):
        p=1/(1+np.exp(-X@w)); w-=lr*(X.T@(p-Y)/len(X)+l2*w)
    return w
S=np.zeros((N,10)); w=None
for i in range(300,N):
    if i==300 or i%100==0: w=fit(max(0,i-300),i)
    S[i]=feat(i)@w
print('监督评分就绪')
BLO=[(300+round(k*(N-300)/6), 300+round((k+1)*(N-300)/6)) for k in range(6)]
def ev(f):
    return [sum(1 for i in range(b1,b2) if tails[i] in set(np.argsort(-f(i),kind='stable')[:7].tolist()))/(b2-b1) for b1,b2 in BLO]
CN={k:C[k]/C[k].max(axis=1,keepdims=True) for k in M}
print('\n%-24s 均值   块分布'%'候选')
for name,f in [('24池密度', lambda i: CN['24'][i]),
               ('28池密度', lambda i: CN['28'][i]),
               ('24+0.5P', lambda i: CN['24'][i]+0.5*S[i]),
               ('监督排序 v8', lambda i: S[i]),
               ('0.5·监督+0.5·28密度', lambda i: 0.5*S[i]+0.5*CN['28'][i])]:
    r=ev(f); print('%-24s %5.2f%%  %s'%(name,np.mean(r)*100,' '.join('%.1f'%(x*100) for x in r)))
w_last=np.round(fit(N-300,N),3); print('\n末次权重(24/28/38计数,尾20/50频率,遗漏,平码尾20,邻尾,锚尾,港等,港邻,转移,期号):',w_last.tolist())
