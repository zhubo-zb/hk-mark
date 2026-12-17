# -*- coding: utf-8 -*-
"""7尾 v11：整数打分（消除浮点伪并列），并列分摊口径 + 6 块稳健，动量窗网格"""
import json, numpy as np, itertools
dr=json.load(open('ao_draws.json',encoding='utf-8')); dr.sort(key=lambda r:(r['date'],r['period']))
M={k:json.load(open(f,encoding='utf-8')) for k,f in (('38','m38_auto.json'),('28','m28_auto.json'),('24','m24_auto.json'))}
N=len(M['38']['hist']); a=dr[-N:]
tails=np.array([int(M['38']['hist'][i][2])%10 for i in range(N)])
Cn={k:np.zeros((N,10),dtype=int) for k in M}
for k in M:
    for i in range(N):
        for v in M[k]['hist'][i][3].split(): Cn[k][i][int(v)%10]+=1
def mom(k,W):
    out=np.zeros((N,10),dtype=int)
    for i in range(N):
        out[i]=Cn[k][max(0,i-W):i].sum(axis=0)
    return out
M5_24=mom('24',5); M5_28=mom('28',5); M8_24=mom('24',8); M3_24=mom('24',3)
BLO=[(300+round(k*(N-300)/6), 300+round((k+1)*(N-300)/6)) for k in range(6)]
def hit_share(s,i,K=7):
    v=sorted(s,reverse=True); th=v[K-1]
    above=sum(1 for t in range(10) if s[t]>th)
    if s[tails[i]]>th: return 1.0
    if s[tails[i]]<th: return 0.0
    eq=[t for t in range(10) if s[t]==th]
    return (K-above)/float(len(eq))
def hit_stable(s,i,K=7):
    return 1.0 if tails[i] in set(np.argsort(-s,kind='stable')[:K].tolist()) else 0.0
def ev(f,mode='share'):
    out=[]
    for b1,b2 in BLO:
        h=sum((hit_share(f(i),i) if mode=='share' else hit_stable(f(i),i)) for i in range(b1,b2))
        out.append(h/(b2-b1))
    return np.array(out)
print('就绪 N=%d'%N)
def report(name,f):
    r=ev(f); s=ev(f,'stable')
    print('%-30s 分摊均值 %5.2f%% 最差 %5.2f%% | 稳定序 %5.2f%%'%(name,np.mean(r)*100,min(r)*100,np.mean(s)*100))
print('\n--- 基线 ---')
report('锚尾±3', lambda i: np.array([1 if (abs(t-((int(a[i-1]['nums'][0])+int(a[i-1]['nums'][1]))%10))<=3) else 0 for t in range(10)],dtype=float))
report('24池计码', lambda i: Cn['24'][i].astype(float))
report('28池计码', lambda i: Cn['28'][i].astype(float))
report('层权 300/100/30', lambda i: (300*Cn['24'][i]+100*Cn['28'][i]+30*Cn['38'][i]).astype(float))
print('\n--- 动量网格（层权 + w*近W期24池累计）---')
best=None
for d,W in itertools.product([10,30,60,100,200],[3,5,8,13]):
    mm=mom('24',W)
    f=lambda i,d=d,mm=mm: (300*Cn['24'][i]+100*Cn['28'][i]+30*Cn['38'][i]+d*mm[i]).astype(float)
    r=ev(f); m=np.mean(r); mnn=min(r)
    if best is None or m>best[0]: best=(m,mnn,d,W,r)
    print('  w=%3d W=%2d → %5.2f%% 最差 %5.2f%%'%(d,W,m*100,mnn*100))
print('\n最优动量 w=%d W=%d 均值 %.2f%% 最差 %.2f%%'%(best[2],best[3],best[0]*100,best[1]*100))
