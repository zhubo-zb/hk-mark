# -*- coding: utf-8 -*-
"""7尾 v6：分层池(24/28/38)词典型候选 + 监督排序，验证/留出口径"""
import json, numpy as np
dr=json.load(open('ao_draws.json',encoding='utf-8')); dr.sort(key=lambda r:(r['date'],r['period']))
M={k:json.load(open(f,encoding='utf-8')) for k,f in (('38','m38_auto.json'),('28','m28_auto.json'),('24','m24_auto.json'))}
N=len(M['38']['hist']); a=dr[-N:]
tails=np.array([int(M['38']['hist'][i][2])%10 for i in range(N)])
pms=[[int(n)%10 for n in r['nums']] for r in a]
C={k:np.array([[0]*10 for _ in range(N)],dtype=float) for k in M}
for k in M:
    for i in range(N):
        for v in M[k]['hist'][i][3].split(): C[k][i][int(v)%10]+=1
CN={k:C[k]/C[k].max(axis=1,keepdims=True) for k in M}
P=np.zeros((N,10)); w=None
def feats(i):
    F=np.zeros((10,10)); lt=tails[i-1] if i>0 else 0
    for t in range(10):
        F[t]=[np.mean(tails[max(0,i-20):i]==t), np.mean(tails[max(0,i-50):i]==t), np.mean(tails[max(0,i-100):i]==t),
              min(next((k for k in range(1,60) if i-k<0 or tails[i-k]==t),60),40)/40.0,
              sum(row.count(t) for row in pms[max(0,i-20):i])/120, sum(row.count(t) for row in pms[max(0,i-50):i])/300,
              (sum(1 for k in range(1,i) if tails[k-1]==lt and tails[k]==t)+2)/(sum(1 for k in range(1,i) if tails[k-1]==lt)+20)*10,
              1.0 if min(abs(t-lt),10-abs(t-lt))==1 else 0, 1.0 if t==(int(a[i-1]['nums'][0])+int(a[i-1]['nums'][1]))%10 else 0, 0.0]
    return F
def fit(a0,b,l2=0.03,iters=350,lr=0.4):
    X=np.concatenate([feats(k) for k in range(a0,b)])
    Y=np.array([1.0 if tails[k]==t else 0.0 for k in range(a0,b) for t in range(10)])
    w=np.zeros(10)
    for _ in range(iters):
        p=1/(1+np.exp(-X@w)); w-=lr*(X.T@(p-Y)/len(X)+l2*w)
    return w
for i in range(300,N):
    if i%100==0 or i==300: w=fit(max(0,i-300),i)
    P[i]=1/(1+np.exp(-(feats(i)@w)))
print('就绪')

def top7(i, s):
    return set(np.argsort(-s, kind='stable')[:7].tolist())
def ev(f, a0=300, b0=N):
    h=sum(1 for i in range(a0,b0) if tails[i] in top7(i,f(i))); return h,b0-a0
cands={}
cands['A 24池密度']        = lambda i: CN['24'][i]
cands['B 24+0.5P']        = lambda i: CN['24'][i]+0.5*P[i]
cands['C 24+28']          = lambda i: CN['24'][i]+0.5*CN['28'][i]
cands['D 24+28+38']       = lambda i: CN['24'][i]+0.5*CN['28'][i]+0.25*CN['38'][i]
cands['E 分层字典序 24>28>38>P'] = lambda i: C['24'][i]*1000+C['28'][i]*10+C['38'][i]+0.5*P[i]
cands['F 24+28+38+2P']     = lambda i: CN['24'][i]+CN['28'][i]+CN['38'][i]+2*P[i]
cands['G 24密度*近20动量'] = lambda i: CN['24'][i]*(1+0.6*np.array([np.mean(tails[max(0,i-20):i]==t) for t in range(10)])*10/10)
cands['H 24密度+尾遗漏']   = lambda i: CN['24'][i]+0.15*np.array([min(next((k for k in range(1,60) if i-k<0 or tails[i-k]==t),60),40)/40.0 for t in range(10)])
print('\n候选                 全窗口           验证段         留出段')
for name,f in cands.items():
    hf,tf=ev(f); hv,tv=ev(f,1400,1814); hh,th=ev(f,1814,N)
    print('%-22s %6.2f%% (%4d)  %6.2f%%  %6.2f%%'%(name,hf*100.0/tf,hf,hv*100.0/tv,hh*100.0/th))
print('\n[最优候选分年]')
bestf=cands['E 分层字典序 24>28>38>P']
for y in range(2021,2027):
    idx=[i for i in range(300,N) if a[i]['date'].startswith(str(y))]
    h=sum(1 for i in idx if tails[i] in top7(i,bestf(i)))
    print('  %d  %.2f%% (%d/%d)'%(y,h*100.0/len(idx),h,len(idx)))
