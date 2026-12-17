# -*- coding: utf-8 -*-
"""7尾 v14：期尾（期号尾数）→ 特尾 条件矩阵，与三池分层融合"""
import json, numpy as np
dr=json.load(open('ao_draws.json',encoding='utf-8')); dr.sort(key=lambda r:(r['date'],r['period']))
N=2164; A=dr[-N:]
M38=json.load(open('m38_auto.json',encoding='utf-8'))
M24T=json.load(open('m24_tail.json',encoding='utf-8')); M28T=json.load(open('m28_tail.json',encoding='utf-8'))
tails=np.array([int(M38['hist'][i][2])%10 for i in range(N)])
def counts(s):
    c=np.zeros(10,dtype=int)
    for v in str(s).split(): c[int(v)%10]+=1
    return c
C24T=np.array([counts(M24T['hist'][i][3]) for i in range(N)])
C28T=np.array([counts(M28T['hist'][i][3]) for i in range(N)])
C38=np.array([counts(M38['hist'][i][3]) for i in range(N)])
BASE=lambda i: 300*C24T[i]+150*C28T[i]+30*C38[i]
q=np.array([int(A[i]['period'])%10 for i in range(N)])
dw=np.array([int(A[i]['date'][-2:])%10 for i in range(N)])
print('特尾==期尾 %d/%d=%.2f%% | 特尾==日尾 %.2f%%'%(sum(tails[k]==q[k] for k in range(N)),N,sum(tails[k]==q[k] for k in range(N))*100.0/N,sum(tails[k]==dw[k] for k in range(N))*100.0/N))
def cond(gv, alpha=1.0):
    P=np.zeros((N,10,10))
    cnt=np.zeros((10,10)); tot=np.zeros(10)
    for i in range(N):
        for g in range(10):
            P[i][g]=(cnt[g]+alpha)/(tot[g]+10*alpha) if tot[g] else np.full(10,0.1)
        cnt[gv[i]][tails[i]]+=1; tot[gv[i]]+=1
    return P
Mq=cond(q); Md=cond(dw)
def hit_share(s,i,Kk=7):
    v=sorted(s,reverse=True); th=v[Kk-1]
    if s[tails[i]]>th: return 1.0
    if s[tails[i]]<th: return 0.0
    above=sum(1 for t in range(10) if s[t]>th); eq=[t for t in range(10) if s[t]==th]
    return (Kk-above)/float(len(eq))
BLO=[(300+round(k*(N-300)/6), 300+round((k+1)*(N-300)/6)) for k in range(6)]
def ev(f,a0=300,b0=N): return sum(hit_share(f(i),i) for i in range(a0,b0))/(b0-a0)
def rep(name,f):
    bl=[ev(f,x,y) for x,y in BLO]
    print('%-36s 全 %6.2f 最差 %6.2f 留出 %6.2f'%(name,ev(f)*100,min(bl)*100,ev(f,1500,N)*100))
rep('基线三池 300/150/30', BASE)
for lam in (0.3,1.0,3.0,10.0,30.0,100.0):
    rep('基线 +%.1f*期尾P'%lam, lambda i,lam=lam: BASE(i)+lam*Mq[i][q[i]])
for lam in (3.0,10.0,30.0):
    rep('基线 +%.1f*日尾P'%lam, lambda i,lam=lam: BASE(i)+lam*Md[i][dw[i]])
print('\n--- 期尾条件分布（全样本 2164）---')
for g in range(10):
    rows=[i for i in range(N) if q[i]==g]
    ct=np.bincount(tails[rows],minlength=10)
    mx=ct.max(); mn=ct.min()
    print(' 期尾%d n=%d 特尾最高 %.1f%%(%d) 最低 %.1f%%(%d)'%(g,len(rows),mx*100.0/len(rows),int(ct.argmax()),mn*100.0/len(rows),int(ct.argmin())))
