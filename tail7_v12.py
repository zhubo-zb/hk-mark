# -*- coding: utf-8 -*-
"""7尾 v12：按码稳定度加权（码在近W期 24池出现次数作为权重）"""
import json, numpy as np, itertools
dr=json.load(open('ao_draws.json',encoding='utf-8')); dr.sort(key=lambda r:(r['date'],r['period']))
M={k:json.load(open(f,encoding='utf-8')) for k,f in (('38','m38_auto.json'),('28','m28_auto.json'),('24','m24_auto.json'))}
N=len(M['38']['hist']); a=dr[-N:]
tails=np.array([int(M['38']['hist'][i][2])%10 for i in range(N)])
P24=[[int(v) for v in M['24']['hist'][i][3].split()] for i in range(N)]
P28=[[int(v) for v in M['28']['hist'][i][3].split()] for i in range(N)]
P38=[[int(v) for v in M['38']['hist'][i][3].split()] for i in range(N)]
Cn={k:np.zeros((N,10),dtype=int) for k in M}
for k,pp in (('24',P24),('28',P28),('38',P38)):
    for i in range(N):
        for v in pp[i]: Cn[k][i][v%10]+=1
# 码稳定度：近 W 期在 24 池出现次数
def stab(W):
    S=np.zeros((N,10))
    hist=np.zeros((N,50),dtype=int)
    for i in range(N):
        for v in P24[i]: hist[i][v]=1
        for i2 in range(1,N): hist[i2]+=hist[i2-1]
    for i in range(N):
        c=np.zeros(10); base=hist[max(0,i-W)-1] if i-W-1>=0 else np.zeros(50,dtype=int)
        for v in P24[i]:
            c[v%10]+=hist[i-1][v]-base[v] if i>0 else 0
        S[i]=c
    return S
BLO=[(300+round(k*(N-300)/6), 300+round((k+1)*(N-300)/6)) for k in range(6)]
def hit_share(s,i,K=7):
    v=sorted(s,reverse=True); th=v[K-1]
    if s[tails[i]]>th: return 1.0
    if s[tails[i]]<th: return 0.0
    above=sum(1 for t in range(10) if s[t]>th); eq=[t for t in range(10) if s[t]==th]
    return (K-above)/float(len(eq))
def ev(f):
    return np.array([sum(hit_share(f(i),i) for i in range(b1,b2))/(b2-b1) for b1,b2 in BLO])
def report(name,f):
    r=ev(f); print('%-34s 均值 %5.2f%% 最差 %5.2f%% | %s'%(name,np.mean(r)*100,min(r)*100,' '.join('%.1f'%(x*100) for x in r)))
print('就绪')
report('层权基线 300/100/30', lambda i: (300*Cn['24'][i]+100*Cn['28'][i]+30*Cn['38'][i]).astype(float))
for W in (3,5,8,13,21):
    St=stab(W)
    report('稳定度 W=%d 单独'%W, lambda i,St=St: St[i])
    for w in (30,100,300):
        report('层权 + %d*稳定W=%d'%(w,W), lambda i,St=St,w=w: (300*Cn['24'][i]+100*Cn['28'][i]+30*Cn['38'][i]+w*St[i]).astype(float))
