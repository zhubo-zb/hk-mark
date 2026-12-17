import json,datetime,numpy as np,time,sys
import cal,hksl as H
mkt=sys.argv[1]; REP=int(sys.argv[2]); tag=sys.argv[3]
d=json.load(open(mkt))['draws']
seqs=np.array([int(r['issue'][-3:]) for r in d])
months=np.array([int(r['date'][5:7]) for r in d])
wkds=np.array([datetime.date(*map(int,r['date'].split('-'))).weekday() for r in d])
Z,CL,Z2C,INC,N,lys=H.load(mkt)
S,L=cal.buildS_cal(Z,CL,N,Z2C,seqs,months,wkds); W=H.mk_rules(S.shape[2])
r=H.fast(S,W,INC,60); best=float(r.max()); bi=int(r.argmax())
print('%s 实测 %.2f%%  %s  R=%d'%(tag,100*best,' '.join(('+' if W[bi][k]>0 else '−')+L[k] for k in np.nonzero(W[bi])[0]),len(W)),flush=True)
rs=np.empty(REP); rng=np.random.default_rng(99); t0=time.time()
for i in range(REP):
    p=rng.permutation(N); Sp,_=cal.buildS_cal(Z[p],CL[p],N,Z2C,seqs[ p if False else np.arange(N)],months,wkds)
    # 置换只打乱 zseq/cseq，日历位置保持真实
    Sp2,_=cal.buildS_cal(Z[p],CL[p],N,Z2C,seqs,months,wkds)
    rs[i]=H.fast(Sp2,W,INC,60).max()
    if (i+1)%40==0: print('  %d/%d %.2f%% %.0fs'%(i+1,REP,100*rs[i],time.time()-t0),flush=True)
p=float((rs>=best).mean())
print('%s 噪音 中位%.2f%% 95%%%.2f%% max%.2f%%  p=%.3f'%(tag,100*np.median(rs),100*np.percentile(rs,95),100*rs.max(),p))
json.dump(dict(mkt=mkt,best=best,lab=' '.join(('+' if W[bi][k]>0 else '−')+L[k] for k in np.nonzero(W[bi])[0]),
  R=len(W),rep=REP,perm=rs.tolist(),p=p,med=float(np.median(rs)),p95=float(np.percentile(rs,95)),mx=float(rs.max())),
  open('perm_cal_%s.json'%tag,'w'),ensure_ascii=False)
