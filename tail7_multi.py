# -*- coding: utf-8 -*-
"""7尾多池融合：38/28/24 三池尾密度 + 尾概率模型，验证段选权、留出段复核"""
import json, numpy as np, itertools
dr=json.load(open('ao_draws.json',encoding='utf-8')); dr.sort(key=lambda r:(r['date'],r['period']))
M={k:json.load(open(f,encoding='utf-8')) for k,f in (('38','m38_auto.json'),('28','m28_auto.json'),('24','m24_auto.json'))}
N=len(M['38']['hist']); a=dr[-N:]
tails=[int(x[2])%10 for x in M['38']['hist']]
for k in M: assert len(M[k]['hist'])==N
# 校验三池与开奖对齐
for k in M:
    bad=sum(1 for i in range(N) if int(M[k]['hist'][i][2])!=int(a[i]['sp']))
    print('池%s special 不匹配 %d 期'%(k,bad))
pms=[[int(n)%10 for n in r['nums']] for r in a]
anchors=[(int(r['nums'][0])+int(r['nums'][1]))%10 for r in a]
def CNT(k,i):
    c=np.zeros(10)
    for v in M[k]['hist'][i][3].split(): c[int(v)%10]+=1
    return c
C={k:[CNT(k,i) for i in range(N)] for k in M}
CN={k:[(c/c.max() if c.max()>0 else c) for c in C[k]] for k in M}
def feats(i):
    F=np.zeros((10,10)); lt=tails[i-1] if i>0 else 0
    for t in range(10):
        c20=float(np.sum(np.array(tails[max(0,i-20):i])==t))/20
        c50=float(np.sum(np.array(tails[max(0,i-50):i])==t))/50
        c100=float(np.sum(np.array(tails[max(0,i-100):i])==t))/100
        gap=0
        for k in range(i-1,max(-1,i-60),-1):
            if tails[k]==t: break
            gap+=1
        p20=sum(row.count(t) for row in pms[max(0,i-20):i])/120
        p50=sum(row.count(t) for row in pms[max(0,i-50):i])/300
        fl=sum(1 for k in range(1,i) if tails[k-1]==lt and tails[k]==t); bs=sum(1 for k in range(1,i) if tails[k-1]==lt)
        anc=anchors[i-1] if i>0 else 0
        F[t]=[c20,c50,c100,min(gap,40)/40.0,p20,p50,(fl+2)/(bs+20.0)*10,
              1.0 if min(abs(t-lt),10-abs(t-lt))==1 else 0,
              1.0 if t==anc else 0, 1.0 if abs(t-anc)<=3 else 0]
    return F
def fit(a0,b,l2=0.03,iters=350,lr=0.4):
    X=np.concatenate([feats(k) for k in range(a0,b)])
    Y=np.array([1.0 if tails[k]==t else 0.0 for k in range(a0,b) for t in range(10)])
    w=np.zeros(10)
    for _ in range(iters):
        p=1/(1+np.exp(-X@w)); w-=lr*(X.T@(p-Y)/len(X)+l2*w)
    return w
# 滚动重训（每 100 期一次，只用当期及之前数据）
P=np.zeros((N,10)); w=None
for i in range(300,N):
    if w is None or i%100==0: w=fit(max(0,i-300),i)
    P[i]=1/(1+np.exp(-(feats(i)@w)))
print('尾模型就绪')
def score(i,w38,w28,w24,lam,smooth=0.0):
    s=w38*CN['38'][i]+w28*CN['28'][i]+w24*CN['24'][i]
    if smooth:
        s=(np.roll(s,1)+s+np.roll(s,-1))/3.0*smooth+s*(1-smooth)
    return s+lam*P[i]
def ev(w38,w28,w24,lam,smooth,K=7,a0=300,b0=N):
    h=0;t=0
    for i in range(a0,b0):
        s=score(i,w38,w28,w24,lam,smooth)
        if tails[i] in set(np.argsort(-s)[:K].tolist()): h+=1
        t+=1
    return h,t
print('\n=== 单池密度 7尾 ===')
for k in ('38','28','24'):
    w=(1 if k=='38' else 0, 1 if k=='28' else 0, 1 if k=='24' else 0, 0, 0)
    hv,tv=ev(*w,7,1400,1814); hh,th=ev(*w,7,1814,N); hf,tf=ev(*w,7)
    print('  池%s 全 %.2f%% 验证 %.2f%% 留出 %.2f%% (%d/%d)'%(k,hf*100.0/tf,hv*100.0/tv,hh*100.0/th,hh,th))
best=None
for w38,w28,w24,lam,sm in itertools.product([0,0.25,0.5,1.0],[0,0.25,0.5,1.0],[0,0.25,0.5,1.0],[0,0.5],[0,0.3]):
    if w38+w28+w24==0: continue
    hv,tv=ev(w38,w28,w24,lam,sm,7,1400,1814)
    r=hv/tv
    if best is None or r>best[0]: best=(r,(w38,w28,w24,lam,sm))
print('\n验证段最优: %.2f%%  参数 %s'%(best[0]*100,best[1]))
w38,w28,w24,lam,sm=best[1]
hf,tf=ev(w38,w28,w24,lam,sm); hh,th=ev(w38,w28,w24,lam,sm,7,1814,N)
print('  全窗口 %.2f%% (%d/%d) | 留出 %.2f%% (%d/%d)'%(hf*100.0/tf,hf,tf,hh*100.0/th,hh,th))
print('  分年:')
for y in range(2021,2027):
    idx=[i for i in range(300,N) if a[i]['date'].startswith(str(y))]
    h=sum(1 for i in idx if tails[i] in set(np.argsort(-score(i,w38,w28,w24,lam,sm))[:7].tolist()))
    print('    %d  %.2f%%  (%d/%d)'%(y,h*100.0/len(idx),h,len(idx)))
print('\n=== 尾数 K 敏感性（最优参数）===')
for K in (6,7,8,9):
    h,t=ev(w38,w28,w24,lam,sm,K); print('  K=%d 全 %.2f%%'%(K,h*100.0/t))
