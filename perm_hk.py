# -*- coding: utf-8 -*-
"""港彩：3362 条规则全搜索 + 400 次置换（置换里也重跑全搜索取最优，才叫诚实门槛）"""
import json,numpy as np,time
import hksl as H
Z,CL,Z2C,INC,N,lys=H.load('hk_hist.json')
S,LBL=H.buildS(Z,CL,N,Z2C); W=H.mk_rules(S.shape[2])
START=60
r=H.fast(S,W,INC,START)
best=float(r.max()); bi=int(r.argmax())
lab=' '.join(('+' if W[bi][k]>0 else '−')+LBL[k] for k in np.nonzero(W[bi])[0])
print('实测最高 %.2f%%  %s'%(100*best,lab),flush=True)
REP=400; rs=np.empty(REP); rng=np.random.default_rng(2026)
t0=time.time()
for i in range(REP):
    p=rng.permutation(N); Sp,_=H.buildS(Z[p],CL[p],N,Z2C)
    rs[i]=H.fast(Sp,W,INC,START).max()
    if (i+1)%50==0: print('  %d/%d  本轮%.2f%%  已%.0fs'%(i+1,REP,100*rs[i],time.time()-t0),flush=True)
p=float((rs>=best).mean())
print('噪音 中位%.2f%% 90%.2f%% 95%.2f%% 99%.2f%% max%.2f%%'%(100*np.median(rs),100*np.percentile(rs,90),100*np.percentile(rs,95),100*np.percentile(rs,99),100*rs.max()))
print('→ p=%.3f  %s'%(p,'过' if p<0.05 else '不过'))
top=np.argsort(-r)[:20]
json.dump(dict(best=best,lab=lab,rep=REP,perm=rs.tolist(),p=p,med=float(np.median(rs)),
  p90=float(np.percentile(rs,90)),p95=float(np.percentile(rs,95)),p99=float(np.percentile(rs,99)),
  mx=float(rs.max()),start=START,
  top20=[dict(lab=' '.join(('+' if W[i][k]>0 else '−')+LBL[k] for k in np.nonzero(W[i])[0]),rate=float(r[i])) for i in top]),
  open('perm_hk.json','w'),ensure_ascii=False)
np.save('hk_rates.npy',r); json.dump(LBL,open('hk_lbl.json','w'),ensure_ascii=False)
for i in top[:10]: print('  %6.2f%%  %s'%(100*r[i],' '.join(('+' if W[i][k]>0 else '−')+LBL[k] for k in np.nonzero(W[i])[0])))
