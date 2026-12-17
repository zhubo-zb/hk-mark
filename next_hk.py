# -*- coding: utf-8 -*-
import json,numpy as np
exec(open('transfer.py').read().split("res={}")[0])
ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
exec(open('num_model.py').read().split('# ---------------- 切分')[0])
Z,S,D=load('hk_hist.json'); N=len(Z)
F=feats(Z,S)
c=np.zeros((N+1,12)); np.add.at(c,(np.arange(1,N+1),Z),1); c=np.cumsum(c,axis=0)
row=np.zeros((12,10))
for j,w in enumerate((5,10,20,50,100)):
    row[:,j]=c[N]-c[max(0,N-w)]
pos=np.where(Z[:,None]==np.arange(12)[None,:],np.arange(N)[:,None],-1)
last=np.maximum.accumulate(pos,axis=0)[-1]
row[:,5]=np.clip(N-1-last,0,150)
row[:,6]=(c[N]-c[max(0,N-20)])-(c[max(0,N-20)]-c[max(0,N-40)])
row[:,7]=np.eye(12)[Z[-1]]; row[:,8]=np.eye(12)[Z[-2]]
cnt=np.zeros((13,12)); prv=-1
for t in range(N):
    if prv>=0: cnt[prv,Z[t]]+=1
    prv=Z[t]
r=cnt[prv]; row[:,9]=r/(r.sum()+1.0)
X,y,T=make_xy(F,Z,80); m=fit(X,y)
P=np.asarray(m.predict_proba(row)); P=P[:,1] if P.ndim==2 else P
rank=list(np.argsort(-P)); sel=[ORDER[i] for i in rank[:9]]
cmt=codes_map(2026); num2z={c:z for z in ORDER for c in cmt[z]}
codes=sorted([x for x in range(1,50) if num2z[x] in set(sel)])
rec=json.load(open('hk_hist.json'))['draws'][-1]
print('港彩最新：%s 第 %s 期 特 %s（%s）'%(rec['date'],rec['issue'],rec['special'],ORDER[Z[-1]]))
print('港彩 132 期九肖：',' '.join(sel))
print('共 %d 码'%len(codes),' '.join('%02d'%x for x in codes))
print('概率',' '.join('%s%.1f'%(ORDER[i],100*float(P[i])) for i in rank))
