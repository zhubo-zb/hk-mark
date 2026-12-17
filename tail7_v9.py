# -*- coding: utf-8 -*-
"""7尾 v9：分层深度权重网格（24/28/38 计码×层权），6 块评估，选最稳"""
import json, numpy as np, itertools
dr=json.load(open('ao_draws.json',encoding='utf-8')); dr.sort(key=lambda r:(r['date'],r['period']))
M={k:json.load(open(f,encoding='utf-8')) for k,f in (('38','m38_auto.json'),('28','m28_auto.json'),('24','m24_auto.json'))}
N=len(M['38']['hist']); a=dr[-N:]
tails=np.array([int(M['38']['hist'][i][2])%10 for i in range(N)])
C={k:np.zeros((N,10)) for k in M}
for k in M:
    for i in range(N):
        for v in M[k]['hist'][i][3].split(): C[k][i][int(v)%10]+=1
BLO=[(300+round(k*(N-300)/6), 300+round((k+1)*(N-300)/6)) for k in range(6)]
def blocks(f):
    return [sum(1 for i in range(b1,b2) if tails[i] in set(np.argsort(-f(i),kind='stable')[:7].tolist()))/(b2-b1) for b1,b2 in BLO]
best=None; rows=[]
for w24,w28,w38 in itertools.product([3,5,8],[0.5,1,2,3],[0,0.3,0.5,1]):
    f=lambda i,w24=w24,w28=w28,w38=w38: w24*C['24'][i]+w28*C['28'][i]+w38*C['38'][i]
    r=blocks(f); m=np.mean(r); mn=np.min(r)
    rows.append((m,mn,w24,w28,w38,r))
    if best is None or m>best[0]: best=(m,w24,w28,w38,r)
rows.sort(reverse=True)
print('前 8 名（按块均值）:')
for m,mn,w24,w28,w38,r in rows[:8]:
    print('  w24=%.0f w28=%.1f w38=%.1f 均值 %.2f%% 最差块 %.2f%% | %s'%(w24,w28,w38,m*100,mn*100,' '.join('%.1f'%(x*100) for x in r)))
m,w24,w28,w38,r=best
f=lambda i: w24*C['24'][i]+w28*C['28'][i]+w38*C['38'][i]
h=sum(1 for i in range(300,N) if tails[i] in set(np.argsort(-f(i),kind='stable')[:7].tolist()))
hh=sum(1 for i in range(1814,N) if tails[i] in set(np.argsort(-f(i),kind='stable')[:7].tolist()))
print('\n选中 w24=%.0f w28=%.1f w38=%.1f → 全窗口 %.2f%% (%d/%d) 留出 %.2f%% (%d/350)'%(w24,w28,w38,h*100.0/(N-300),h,N-300,hh*100.0/350,hh))
print('分年:')
for y in range(2021,2027):
    idx=[i for i in range(300,N) if a[i]['date'].startswith(str(y))]
    hh2=sum(1 for i in idx if tails[i] in set(np.argsort(-f(i),kind='stable')[:7].tolist()))
    print('  %d %.2f%% (%d/%d)'%(y,hh2*100.0/len(idx),hh2,len(idx)))
print('K 敏感性:', ['K=%d %.2f%%'%(K, sum(1 for i in range(300,N) if tails[i] in set(np.argsort(-f(i),kind='stable')[:K].tolist()))*100.0/(N-300)) for K in (6,7,8)])
