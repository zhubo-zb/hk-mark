# -*- coding: utf-8 -*-
import json
from tail_struct2 import *  # noqa
import tail_struct2 as T
K=7
def flags_quota(q24,q28,q38):
    F=[]
    for i in range(300,T.n):
        tb=T.prior(T.per[i]%10,T.pms[i],i)
        s=T.sc_total(T.C24[i],T.C28[i],T.C38[i])
        chosen=[]
        for c,q in ((T.C24[i],q24),(T.C28[i],q28),(T.C38[i],q38)):
            for t in sorted(range(10),key=lambda x:(-c[x],-tb[x],x)):
                if q<=0: break
                if t not in chosen: chosen.append(t); q-=1
        for t in sorted(range(10),key=lambda x:(-s[x],-tb[x],x)):
            if len(chosen)>=K: break
            if t not in chosen: chosen.append(t)
        F.append(1 if T.sp[i] in chosen[:K] else 0)
    return F
def flags_base():
    F=[]
    for i in range(300,T.n):
        tb=T.prior(T.per[i]%10,T.pms[i],i)
        s=T.sc_total(T.C24[i],T.C28[i],T.C38[i])
        order=sorted(range(10),key=lambda x:(-s[x],-tb[x],x))
        F.append(1 if T.sp[i] in order[:K] else 0)
    return F
def stat(F,tag):
    L=len(F); f=lambda a,b: sum(F[a:b])*100.0/(b-a)
    B6=[(round(j*L/6),round((j+1)*L/6)) for j in range(6)]
    print('%-16s 全%6.2f 前半%6.2f 后半%6.2f 最差块%6.2f 留出%6.2f'%(tag,sum(F)*100.0/L,f(0,L//2),f(L//2,L),min(f(*x) for x in B6),f(L-364,L)))
stat(flags_base(),'base')
stat(flags_quota(5,1,0),'quota 5/1/0')
stat(flags_quota(5,0,0),'quota 5/0/0')
