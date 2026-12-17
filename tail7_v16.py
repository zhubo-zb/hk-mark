# -*- coding: utf-8 -*-
"""7尾 v16：遗漏值（该尾距上次出特码的期数）分桶实证 + 作为主权重/裁决"""
import json, numpy as np
M38=json.load(open('m38_auto.json',encoding='utf-8'))
M24T=json.load(open('m24_tail.json',encoding='utf-8')); M28T=json.load(open('m28_tail.json',encoding='utf-8'))
H=M38['hist']; n=len(H)
sp=np.array([int(H[i][2])%10 for i in range(n)])
def counts(s):
    c=np.zeros(10,dtype=int)
    for v in str(s).split(): c[int(v)%10]+=1
    return c
C24=np.array([counts(M24T['hist'][i][3]) for i in range(n)])
C28=np.array([counts(M28T['hist'][i][3]) for i in range(n)])
C38=np.array([counts(H[i][3]) for i in range(n)])
BASE=lambda i: 300*C24[i]+150*C28[i]+30*C38[i]
# 遗漏：gaps[i][t] = i - 上次 sp==t 的位置（用 [0,i) 数据）
gaps=np.zeros((n,10),dtype=int)
last=np.full(10,-1)
for i in range(n):
    gaps[i]=[ i-last[t] if last[t]>=0 else 999 for t in range(10)]
    last[sp[i]]=i
print('--- 遗漏分桶：该尾出特码的比例（第300期起，按当期遗漏）---')
BUCK=[(1,3),(4,6),(7,10),(11,15),(16,20),(21,25),(26,35),(36,60),(61,999)]
tot=np.zeros(9); hitc=np.zeros(9)
for i in range(300,n):
    for t in range(10):
        g=gaps[i][t]
        for k,(a,b) in enumerate(BUCK):
            if a<=g<=b:
                tot[k]+=1; hitc[k]+=(sp[i]==t); break
for (a,b),h,c in zip(BUCK,hitc,tot):
    print('  遗漏 %3d-%3d  出码率 %5.2f%%  (n=%d)'%(a,min(b,999),h*100.0/c if c else 0,c))
def hit_share(s,i,Kk=7):
    v=sorted(s,reverse=True); th=v[Kk-1]
    if s[i2]==th: pass
    return 0
def share(s,i,Kk=7):
    v=sorted(s,reverse=True); th=v[Kk-1]
    if s[sp[i]]>th: return 1.0
    if s[sp[i]]<th: return 0.0
    above=sum(1 for t in range(10) if s[t]>th); eq=[t for t in range(10) if s[t]==th]
    return (Kk-above)/float(len(eq))
BLO=[(300+round(k*(n-300)/6), 300+round((k+1)*(n-300)/6)) for k in range(6)]
def ev(f,a0=300,b0=n): return sum(share(f(i),i) for i in range(a0,b0))/(b0-a0)
def rep(name,f):
    bl=[ev(f,x,y) for x,y in BLO]
    print('%-32s 全 %6.2f 最差 %6.2f 留出 %6.2f'%(name,ev(f)*100,min(bl)*100,ev(f,1500,n)*100))
rep('基线', BASE)
# 遗漏归一（分桶出码率 → 权重）
for a,b in ((1,3),(4,10),(11,999)):
    pass
# 用分桶实测出码率做概率，映射：桶均值
EMPTY=np.zeros(9)
for k in range(9): EMPTY[k]=hitc[k]/tot[k] if tot[k] else 0.1
def gscore(i):
    out=np.zeros(10)
    for t in range(10):
        g=gaps[i][t]
        for k,(a,b) in enumerate(BUCK):
            if a<=g<=b: out[t]=EMPTY[k]; break
    return out
for lam in (30,100,300,600,1000,1500):
    rep('基线 +%d*遗漏率'%lam, lambda i,lam=lam: BASE(i)+lam*(gscore(i)-gscore(i).mean())/ (gscore(i).std()+1e-9))
