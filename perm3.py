# -*- coding: utf-8 -*-
"""向量化版：3362 规则 × 200 次置换"""
import json,time
import numpy as np
import searchlib as SL
S=SL.S; W=SL.W; INC=SL.INC; N=SL.N
def fast(S_,W_,start=100):
    sd=S_.reshape(-1,S_.shape[2]).std(0)+1e-9
    Sn=S_/sd; Wn=W_/sd
    R=len(W_); rates=np.zeros(R); B=400
    for a in range(0,R,B):
        b=min(a+B,R)
        sc=np.tensordot(Sn,Wn[a:b],axes=([2],[1]))
        Bm=sc[start:].transpose(0,2,1).reshape(-1,12)
        idx=np.argpartition(-Bm,8,axis=1)[:,:9]
        inc=np.repeat(INC[start:],b-a,axis=0)
        rates[a:b]=inc[np.arange(Bm.shape[0])[:,None],idx].any(1).reshape(-1,b-a).mean(0)
    return rates
t0=time.time(); r=fast(S,W)
best=r.max(); print('实测最高 %.2f%% #%d %s (%.1fs)'%(100*best,r.argmax(),SL.label(W[r.argmax()]),time.time()-t0),flush=True)
REP=200; rs=[]; rng=np.random.default_rng(2026)
for it in range(REP):
    p=rng.permutation(N)
    Sp,_=SL.buildS(SL.Z[p],SL.CL[p])
    rs.append(fast(Sp,W).max())
    if it%25==0: print('  %d/%d 本轮 %.2f%%'%(it+1,REP,100*rs[-1]),flush=True)
rs=np.array(rs)
print('噪音 中位%.2f%% 90%.2f%% 95%.2f%% 99%.2f%% max%.2f%%'%(100*np.median(rs),100*np.percentile(rs,90),100*np.percentile(rs,95),100*np.percentile(rs,99),100*rs.max()))
print('p=%.3f'%float((rs>=best).mean()))
json.dump(dict(best=float(best),lab=SL.label(W[r.argmax()]),R=len(W),rep=REP,perm=rs.tolist(),
               p=float((rs>=best).mean()),med=float(np.median(rs)),p95=float(np.percentile(rs,95)),
               p99=float(np.percentile(rs,99)),mx=float(rs.max())),open('perm3.json','w'),ensure_ascii=False)
np.save('rates3.npy',r)
