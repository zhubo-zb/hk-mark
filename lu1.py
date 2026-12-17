# -*- coding: utf-8 -*-
import json
from collections import Counter, defaultdict
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
te=[int(r["ns"]) for r in ao]; N=len(te)
print("N",N)
# 号码 012 路
R=[x%3 for x in te]
c=Counter(R)
print("号码路分布:",{k:(c[k],f"{c[k]/N*100:.2f}%") for k in (0,1,2)})
print("理论:",{0:"16/49=32.65",1:"17/49=34.69",2:"16/49=32.65"})
tri=Counter((R[i-1],R[i]) for i in range(1,N))
print("转移矩阵:")
for a in (0,1,2):
    tot=sum(tri[(a,b)] for b in (0,1,2))
    print(f"  上{a}: "+"  ".join(f"→{b} {tri[(a,b)]}({tri[(a,b)]/tot*100:.3f}%)" for b in (0,1,2)))
# 卡方：上期路 -> 下期路 独立性
import math
n=sum(1 for i in range(1,N))
chi=0; tot=sum(tri.values())
for a in (0,1,2):
    ra=sum(tri[(a,b)] for b in (0,1,2))
    for b in (0,1,2):
        cb=c[b]
        e=ra*cb/tot
        chi+=(tri[(a,b)]-e)**2/e
print(f"路转移独立性卡方 {chi:.2f} df=4 临界9.49@95%")
# 连续未出路数
run=Counter(); 
last={0:None,1:None,2:None}
miss={r:0 for r in (0,1,2)}
cond=defaultdict(lambda:[0,0])
for i in range(1,N):
    for r in (0,1,2):
        k=min(miss[r],10)
        cond[k][0]+=1
        if R[i]==r: cond[k][1]+=1
    for r in (0,1,2):
        if R[i]==r: miss[r]=0
        else: miss[r]+=1
print("按'该路已连续未出k期'的本期命中率:")
for k in sorted(cond):
    t,h=cond[k]
    if t>=50: print(f"  未出{k}期: {h}/{t} = {h/t*100:.2f}%")
# 尾 012 路
TR=[x%10%3 for x in te]
ct=Counter(TR)
print("尾路分布:",{k:(ct[k],f"{ct[k]/N*100:.2f}%") for k in (0,1,2)})
print("理论: 尾0(4号) 0路 16号 32.65% | 尾147 1路 15号 | 尾258 2路 ...")
