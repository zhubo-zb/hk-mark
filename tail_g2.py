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
per=[int(H38[i][1]) for i in range(n)]
sp=[int(H38[i][2])%10 for i in range(n)]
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
    zp=[(pc[1 if t in pmset else 0]+1.0)/(pt[1 if t in pmset else 0]+10.0) if pt[1 if t in pmset else 0] else 0.1 for t in range(10)]
    return [zq[t]+zs(zp)[t] for t in range(10)]
def run(gam,cold=0.0):
    h=0; tot=0
    W=(300,200,45)
    for i in range(300,n):
        t=sp[i]
        s=[W[0]*C24[i][q]+W[1]*C28[i][q]+W[2]*C38[i][q] for q in range(10)]
        tb=prior(per[i]%10,pms[i],i)
        if gam: s=[s[q]+gam*tb[q] for q in range(10)]
        if cold:
            for q in range(10):
                if C38[i][q]==0 and C24[i][q]+C28[i][q]<=2: s[q]+=cold
        order=sorted(range(10),key=lambda q:(-s[q],-tb[q],q))
        h+= 1 if t in order[:K] else 0; tot+=1
    return round(h*100.0/tot,2)
print('gamma 细扫（prod 口径 tie-break 用 tb）')
for gam in (0,60,80,100,120,160,200,260):
    print('  gamma=%3d → %6.2f%%'%(gam,run(gam)))
print('冷冷保底（cold bonus）')
for cold in (200,400,600,900):
    print('  cold=%d → %6.2f%%'%(cold,run(0,cold)))
print('组合')
for gam,cold in ((100,200),(100,400),(120,300),(80,500)):
    print('  gamma=%d cold=%d → %6.2f%%'%(gam,cold,run(gam,cold)))
