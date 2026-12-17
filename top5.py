# -*- coding: utf-8 -*-
import json
import numpy as np
import searchlib as SL
S,W,INC=SL.S,SL.W,SL.INC
sd=S.reshape(-1,S.shape[2]).std(0)+1e-9
sc=np.tensordot(S/sd,W/sd,axes=([2],[1]))
rates=[]
for r in range(len(W)):
    s=sc[100:,:,r]; idx=np.argpartition(-s,8,axis=1)[:,:9]
    rates.append(INC[100:][np.arange(s.shape[0])[:,None],idx].any(1).mean())
rates=np.array(rates)
res=[]
for r in np.argsort(-rates)[:5]:
    hits=0;nc=0;ret=0.0;mx=0;c=0
    for t in range(100,SL.N):
        v=sc[t,:,int(r)]; idx=np.argsort(-v)[:9]
        codes=sorted(sum([SL.CMc[t][SL.ORDER[i]] for i in idx],[]))
        h=SL.NUM[t] in set(codes); nc+=len(codes)
        if h: hits+=1; ret+=46.0/len(codes)-1.0; c=0
        else: ret-=1.0; c+=1; mx=max(mx,c)
    n=SL.N-100
    res.append(dict(rule=int(r),lab=SL.label(W[r]),rate=hits/n,nc=nc/n,ret=ret/n,total=ret,mx=mx))
    print('#%-5d %-26s 中%.2f%% 均%.2f码 每元%+.2f%% 总%+.1f手 连错%d'%(r,SL.label(W[r]),100*hits/n,nc/n,100*ret/n,ret,mx))
json.dump(res,open('top5.json','w'),ensure_ascii=False)
np.save('rates3.npy',rates)
