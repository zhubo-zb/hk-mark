# -*- coding: utf-8 -*-
import json
K=7
def counts(s):
    c=[0]*10
    for v in str(s).split(): c[int(v)%10]+=1
    return c
M38=json.load(open('m38_auto.json',encoding='utf-8'))
M28=json.load(open('m28_tail.json',encoding='utf-8'))
M24=json.load(open('m24_tail.json',encoding='utf-8'))
H38,H28,H24=M38['hist'],M28['hist'],M24['hist']
n=min(len(H38),len(H28),len(H24))
per=[int(H38[i][1]) for i in range(n)]; sp=[int(H38[i][2])%10 for i in range(n)]
pms=[set(int(v)%10 for v in str(H38[i][3]).split()) for i in range(n)]
C24=[counts(H24[i][3]) for i in range(n)];C28=[counts(H28[i][3]) for i in range(n)];C38=[counts(H38[i][3]) for i in range(n)]
def zs(v):
    m=sum(v)/10.0; d=(sum((x-m)**2 for x in v)/10.0)**0.5
    return [(x-m)/d if d>1e-12 else 0.0 for x in v]
def prior(qg,pmset,upto):
    qc=[0.0]*10;qt=0;pc=[0.0,0.0];pt=[0,0]
    for j in range(upto):
        if per[j]%10==qg: qc[sp[j]]+=1.0; qt+=1
        b=1 if sp[j] in pms[j] else 0
        pc[b]+=1.0; pt[b]+=1
    zq=zs([(qc[t]+1.0)/(qt+10.0) if qt else 0.1 for t in range(10)])
    zp=zs([(pc[1 if t in pmset else 0]+1.0)/(pt[1 if t in pmset else 0]+10.0) if pt[1 if t in pmset else 0] else 0.1 for t in range(10)])
    return [zq[t]+zp[t] for t in range(10)]
def flags(gam):
    W=(300,200,45); F=[]
    for i in range(300,n):
        s=[W[0]*C24[i][q]+W[1]*C28[i][q]+W[2]*C38[i][q] for q in range(10)]
        tb=prior(per[i]%10,pms[i],i)
        if gam: s=[s[q]+gam*tb[q] for q in range(10)]
        order=sorted(range(10),key=lambda q:(-s[q],-tb[q],q))
        F.append(1 if sp[i] in order[:K] else 0)
    return F
def stat(F,tag):
    L=len(F); s=sum(F)
    f=lambda a,b: sum(F[a:b])*100.0/(b-a)
    B6=[(round(j*(L)/6),round((j+1)*(L)/6)) for j in range(6)]
    print('%-12s 全 %6.2f | 前半 %6.2f 后半 %6.2f | 最差块 %6.2f | 留出(364) %6.2f'%(tag,s*100.0/L,f(0,L//2),f(L//2,L),min(f(*x) for x in B6),f(L-364,L)))
for g in (0,100):
    stat(flags(g),'gamma=%d'%g)
