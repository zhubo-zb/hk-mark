# -*- coding: utf-8 -*-
"""7尾 v15：多弱先验（期尾/日尾/星期/港特尾/上期特尾）与三池层权融合"""
import json, numpy as np, itertools
dr=json.load(open('ao_draws.json',encoding='utf-8')); dr.sort(key=lambda r:(r['date'],r['period']))
hk=sorted(json.load(open('hk_draws.json',encoding='utf-8')), key=lambda r:(r['date'],r['period']))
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
import datetime
wd=np.array([datetime.date.fromisoformat(A[i]['date']).weekday() for i in range(N)])
q10=np.array([int(A[i]['period'])%10 for i in range(N)])
q5=np.array([int(A[i]['period'])%5 for i in range(N)])
d10=np.array([int(A[i]['date'][-2:])%10 for i in range(N)])
d5=np.array([int(A[i]['date'][-2:])%5 for i in range(N)])
# 港特尾：按日期取当日最近一期
hkd=[(r['date'],int(r['sp'])) for r in hk]
def hk_tail_before(ds):
    v=None
    for d,sp in hkd:
        if d<ds: v=sp%10
        else: break
    return v
hkq=np.array([hk_tail_before(A[i]['date']) if hk_tail_before(A[i]['date']) is not None else 0 for i in range(N)])
prev=np.array([tails[i-1] if i>0 else 0 for i in range(N)])
def cond(gv,alpha=1.0):
    P=np.zeros((N,10,10)); cnt=np.zeros((10,10)); tot=np.zeros(10)
    for i in range(N):
        for g in range(10):
            P[i][g]=(cnt[g]+alpha)/(tot[g]+10*alpha) if tot[g] else np.full(10,0.1)
        cnt[gv[i]][tails[i]]+=1; tot[gv[i]]+=1
    return P
G={'期尾10':cond(q10),'期尾5':cond(q5),'日尾10':cond(d10),'日尾5':cond(d5),'星期':cond(wd),'港特尾':cond(hkq),'上期特尾':cond(prev)}
IDX={'期尾10':q10,'期尾5':q5,'日尾10':d10,'日尾5':d5,'星期':wd,'港特尾':hkq,'上期特尾':prev}
def z(P,i,g):
    v=P[i][g]; return (v-v.mean())/(v.std()+1e-9)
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
    print('%-34s 全 %6.2f 最差 %6.2f 留出 %6.2f'%(name,ev(f)*100,min(bl)*100,ev(f,1500,N)*100))
    return ev(f)
rep('基线 300/150/30', BASE)
print('\n--- 单先验（λ=100）---')
for k in G:
    rep('+100z(%s)'%k, lambda i,k=k: BASE(i)+100*z(G[k],i,IDX[k][i]))
print('\n--- 组合 ---')
combos=[('日尾10+期尾10',['日尾10','期尾10']),('日尾10+期尾5+星期',['日尾10','期尾5','星期']),
        ('日尾10+港特尾',['日尾10','港特尾']),('全部七项',list(G.keys())),
        ('日尾10+期尾10+上期特尾',['日尾10','期尾10','上期特尾'])]
for name,ks in combos:
    for lam in (50,100,300):
        f=lambda i,ks=ks,lam=lam: BASE(i)+lam*sum(z(G[k],i,IDX[k][i]) for k in ks)
        rep('%s λ=%d'%(name,lam), f)
