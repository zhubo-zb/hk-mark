# -*- coding: utf-8 -*-
"""修正泄漏后：3362 条规则 × 150 次置换，噪音天花板有多高"""
import json,time
import numpy as np
import searchlib as SL
S,LBL=SL.buildS(SL.Z,SL.CL); W=SL.W; INC=SL.INC; N=SL.N
def fast_rates(S_,W_,start=100):
    sd=S_.reshape(-1,S_.shape[2]).std(0)+1e-9
    Sn=S_/sd; Wn=W_/sd
    R=len(W_); rates=np.zeros(R); B=400
    for a in range(0,R,B):
        b=min(a+B,R)
        sc=np.tensordot(Sn,Wn[a:b],axes=([2],[1]))   # (N,12,Rb)
        Bm=sc[start:].transpose(0,2,1).reshape(-1,12)
        idx=np.argpartition(-Bm,8,axis=1)[:,:9]
        inc=np.repeat(INC[start:],b-a,axis=0)
        rates[a:b]=inc[np.arange(Bm.shape[0])[:,None],idx].any(1).reshape(-1,b-a).mean(0)
    return rates
t0=time.time()
r=fast_rates(S,W)
print('实测最高 %.2f%%  规则 #%d %s  (%.1fs)'%(100*r.max(),r.argmax(),SL.label(W[r.argmax()]),time.time()-t0))
REP=150; rs=[]; rng=np.random.default_rng(7)
for it in range(REP):
    p=rng.permutation(N)
    Sp,_=SL.buildS(SL.Z[p],SL.CL[p])
    rs.append(fast_rates(Sp,W).max())
    if it%25==0: print('  %d/%d 本轮最高 %.2f%%'%(it+1,REP,100*rs[-1]),flush=True)
rs=np.array(rs)
print('噪音分布 中位%.2f%% 90分位%.2f%% 95分位%.2f%% 99分位%.2f%% max%.2f%%'
      %(100*np.median(rs),100*np.percentile(rs,90),100*np.percentile(rs,95),100*np.percentile(rs,99),100*rs.max()))
print('实测%.2f%% → p=%.3f'%(100*r.max(),(rs>=r.max()).mean()))
json.dump(dict(best=float(r.max()),bestlab=SL.label(W[r.argmax()]),rep=REP,R=len(W),
               perm=rs.tolist(),p=float((rs>=r.max()).mean())),open('perm2.json','w'),ensure_ascii=False)
np.save('rates2.npy',r)
