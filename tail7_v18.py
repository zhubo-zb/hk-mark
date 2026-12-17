# -*- coding: utf-8 -*-
"""7尾 v18：三池层权网格，用并列分摊口径（无偏），并做走查"""
import json, numpy as np
M38=json.load(open('m38_auto.json',encoding='utf-8')); H=M38['hist']; n=len(H)
M24=json.load(open('m24_tail.json',encoding='utf-8')); M28=json.load(open('m28_tail.json',encoding='utf-8'))
sp=[int(H[i][2])%10 for i in range(n)]
def cn(s):
    c=[0]*10
    for v in str(s).split(): c[int(v)%10]+=1
    return c
C24=[cn(M24['hist'][i][3]) for i in range(n)]
C28=[cn(M28['hist'][i][3]) for i in range(n)]
C38=[cn(H[i][3]) for i in range(n)]
K=7
def share(w,i):
    s=[w[0]*C24[i][t]+w[1]*C28[i][t]+w[2]*C38[i][t] for t in range(10)]
    v=sorted(s,reverse=True); th=v[K-1]
    if s[sp[i]]>th: return 1.0
    if s[sp[i]]<th: return 0.0
    above=sum(1 for x in s if x>th); eq=sum(1 for x in s if x==th)
    return (K-above)/float(eq)
def ev(w,a0=300,a1=n):
    return sum(share(w,i) for i in range(a0,a1))*100.0/(a1-a0)
BLO=[(300+round(k*(n-300)/6), 300+round((k+1)*(n-300)/6)) for k in range(6)]
GRID=[(w24,w28,w38) for w24 in (150,200,250,300,350,400,500) for w28 in (0,50,100,150,200,250,300) for w38 in (0,15,30,45,60,90) if not(w24==0 and w28==0 and w38==0)]
res=[]
for w in GRID:
    f=ev(w); bl=min(ev(w,x,y) for x,y in BLO); ho=ev(w,1500,n)
    res.append((f,bl,ho,w))
print('生产 300/150/30: 全 %.2f 最差 %.2f 留出 %.2f'%(ev((300,150,30)),min(ev((300,150,30),x,y) for x,y in BLO),ev((300,150,30),1500,n)))
print('\n全窗口前10 / 最差块前6')
for r in sorted(res,reverse=True)[:10]:
    print('%6.2f %6.2f %6.2f  %s'%(r[0],r[1],r[2],r[3]))
print()
for r in sorted(res,key=lambda x:-x[1])[:6]:
    print('%6.2f %6.2f %6.2f  %s'%(r[0],r[1],r[2],r[3]))
