# -*- coding: utf-8 -*-
"""7尾 v17：三池层权联合网格（含走查选权），目标 7尾全窗口+最差块+留出"""
import json, numpy as np, itertools
M38=json.load(open('m38_auto.json',encoding='utf-8'))
M24T=json.load(open('m24_tail.json',encoding='utf-8')); M28T=json.load(open('m28_tail.json',encoding='utf-8'))
H=M38['hist']; n=len(H)
sp=np.array([int(H[i][2])%10 for i in range(n)])
def counts(s):
    c=np.zeros(10,dtype=int)
    for v in str(s).split(): c[int(v)%10]+=1
    return c
C24=np.array([counts(M24T['hist'][i][3]) for i in range(n)],dtype=float)
C28=np.array([counts(M28T['hist'][i][3]) for i in range(n)],dtype=float)
C38=np.array([counts(H[i][3]) for i in range(n)],dtype=float)
def eval_w(w24,w28,w38,a0=300,a1=n):
    hit=0
    for i in range(a0,a1):
        s=w24*C24[i]+w28*C28[i]+w38*C38[i]
        top=np.argsort(-s)[:7]
        if sp[i] in top: hit+=1
    return hit*100.0/(a1-a0)
BLO=[(300+round(k*(n-300)/6), 300+round((k+1)*(n-300)/6)) for k in range(6)]
res=[]
for w24 in (150,200,250,300,350,400,500):
    for w28 in (0,50,100,150,200,250,300):
        for w38 in (0,15,30,45,60,90):
            if w24==0 and w28==0 and w38==0: continue
            f=eval_w(w24,w28,w38)
            bl=min(eval_w(w24,w28,w38,x,y) for x,y in BLO)
            ho=eval_w(w24,w28,w38,1500,n)
            res.append((f,bl,ho,w24,w28,w38))
res.sort(reverse=True)
print('全窗口 最差 留出  w24/w28/w38   (前12)')
for r in res[:12]:
    print('%6.2f %6.2f %6.2f   %d/%d/%d'%(r[0],r[1],r[2],r[3],r[4],r[5]))
print('\n按最差块排序（前8）')
for r in sorted(res,key=lambda x:-x[1])[:8]:
    print('%6.2f %6.2f %6.2f   %d/%d/%d'%(r[0],r[1],r[2],r[3],r[4],r[5]))
print('\n生产档 300/150/30:', '%.2f'%eval_w(300,150,30), ' 最差块 %.2f'%min(eval_w(300,150,30,x,y) for x,y in BLO))
# 走查：每 200 期用过去数据选最优权，再跑下一段
print('\n--- 走查选权（前段定权，后段实测）---')
allc=[(w24,w28,w38) for w24 in (150,200,250,300,350,400,500) for w28 in (0,50,100,150,200,250,300) for w38 in (0,15,30,45,60,90) if not(w24==0 and w28==0 and w38==0)]
segs=[]; s0=300
while s0<n:
    s1=min(s0+200,n); segs.append((s0,s1)); s0=s1
tot=0; cnt=0
for s0,s1 in segs:
    best=max(allc,key=lambda w: eval_w(w[0],w[1],w[2],300,s0) if s0>300 else eval_w(w[0],w[1],w[2]))
    r=eval_w(best[0],best[1],best[2],s0,s1)
    tot+=r*(s1-s0); cnt+=s1-s0
    print(' %4d-%4d 选 %d/%d/%d → %.2f%%'%(s0,s1,best[0],best[1],best[2],r))
print('走查加权平均 %.2f%%（样本 %d）'%(tot/cnt,cnt))
