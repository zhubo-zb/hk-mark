# -*- coding: utf-8 -*-
"""7尾 v13：尾长归一（尾0只有4个号，其余5个）"""
import json, numpy as np, itertools
dr=json.load(open('ao_draws.json',encoding='utf-8')); dr.sort(key=lambda r:(r['date'],r['period']))
M={k:json.load(open(f,encoding='utf-8')) for k,f in (('38','m38_auto.json'),('28','m28_auto.json'),('24','m24_auto.json'))}
N=len(M['38']['hist']); a=dr[-N:]
tails=np.array([int(M['38']['hist'][i][2])%10 for i in range(N)])
Cn={k:np.zeros((N,10),dtype=int) for k in M}
for k in M:
    for i in range(N):
        for v in M[k]['hist'][i][3].split(): Cn[k][i][int(v)%10]+=1
MULT=np.array([5,4,4,4,4,4,4,4,4,4])  # 20/size：尾0有4个号 → 系数5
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
    r=ev(f); print('%-36s 均值 %5.2f%% 最差 %5.2f%% | %s'%(name,np.mean(r)*100,min(r)*100,' '.join('%.1f'%(x*100) for x in r)))
print('就绪')
report('层权原（不去归一）', lambda i: (300*Cn['24'][i]+100*Cn['28'][i]+30*Cn['38'][i]).astype(float))
report('层权 + 尾长归一', lambda i: ((300*Cn['24'][i]+100*Cn['28'][i]+30*Cn['38'][i])*MULT).astype(float))
report('24 仅归一', lambda i: (Cn['24'][i]*MULT).astype(float))
report('28 仅归一', lambda i: (Cn['28'][i]*MULT).astype(float))
print('\n--- 归一后权重网格 ---')
best=None
for w24,w28,w38 in itertools.product([300,500,800],[0,50,100,150],[0,10,20,30,50]):
    f=lambda i,w24=w24,w28=w28,w38=w38: ((w24*Cn['24'][i]+w28*Cn['28'][i]+w38*Cn['38'][i])*MULT).astype(float)
    r=ev(f); m=np.mean(r); mn=min(r)
    if best is None or m>best[0]: best=(m,mn,w24,w28,w38,r)
print('最优 %s 均值 %.2f%% 最差 %.2f%% | %s'%((best[2],best[3],best[4]),best[0]*100,best[1]*100,' '.join('%.1f'%(x*100) for x in best[5])))
w24,w28,w38=best[2],best[3],best[4]
f=lambda i: ((w24*Cn['24'][i]+w28*Cn['28'][i]+w38*Cn['38'][i])*MULT).astype(float)
h=sum(hit_share(f(i),i) for i in range(300,N)); print('\n全窗口(并列分摊) %.2f%% (%d/%d)'%(h*100.0/(N-300),round(h),N-300))
print('分年:')
for y in range(2021,2027):
    idx=[i for i in range(300,N) if a[i]['date'].startswith(str(y))]
    hh=sum(hit_share(f(i),i) for i in idx)
    print('  %d %.2f%%'%(y,hh*100.0/len(idx)))
no=[t for t in range(10) if False]
print('\n350期归一得分:', {t: int((w24*Cn['24'][N-1][t]+0) ) for t in range(10)})
