# -*- coding: utf-8 -*-
"""滚动集成：每 K 期用「当时已知的全部历史」重跑 3362 条规则，取 top-N 规则投票 → 无前视"""
import json,sys,numpy as np
import hksl as H
def run(mkt,K=200,TOPN=50,START=200,B=150):
    Z,CL,Z2C,INC,N,lys=H.load(mkt)
    S,LBL=H.buildS(Z,CL,N,Z2C); W=H.mk_rules(S.shape[2])
    sd=S.reshape(-1,S.shape[2]).std(0)+1e-9
    Sn=S/sd; Wn=W/sd; R=len(W)
    hits=[]
    for t0 in range(START,N,K):
        t1=min(t0+K,N)
        rates=np.zeros(R)
        for a in range(0,R,B):
            b=min(a+B,R)
            sc=np.tensordot(Sn[:t0],Wn[a:b],axes=([2],[1]))
            Bm=sc.transpose(0,2,1).reshape(-1,12)
            idx=np.argpartition(-Bm,8,axis=1)[:,:9]
            inc=np.repeat(INC[:t0],b-a,axis=0)
            rates[a:b]=inc[np.arange(Bm.shape[0])[:,None],idx].any(1).reshape(-1,b-a).mean(0)
        top=np.argsort(-rates)[:TOPN]
        sc2=np.tensordot(Sn[t0:t1],Wn[top],axes=([2],[1]))
        sc2=sc2/(sc2.std(axis=(0,1),keepdims=True)+1e-9)
        sel=np.argpartition(-sc2.sum(2),8,axis=1)[:,:9]
        hits.append(INC[t0:t1][np.arange(t1-t0)[:,None],sel].any(1))
    h=np.concatenate(hits); return float(h.mean()),len(h)
if __name__=='__main__':
    for m in ('mo_hist.json','hk_hist.json'):
        for K in (150,250):
            for TN in (20,50,100):
                r,n=run(m,K,TN)
                print('%s K=%d TOP%d  命中 %.2f%%  n=%d'%(m[:2],K,TN,100*r,n),flush=True)
