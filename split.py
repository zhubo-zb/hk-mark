# -*- coding: utf-8 -*-
"""分割复现：前一半挑规则，后一半验；再反过来验一次。这才是"这点优势是不是真的"的直接答案"""
import numpy as np,json
import hksl as H
def rate_on(S,Wn,INC,rows,B=200):
    R=Wn.shape[0]; n=len(rows); rates=np.zeros(R)
    for a in range(0,R,B):
        b=min(a+B,R)
        sc=np.tensordot(S[rows],Wn[a:b],axes=([2],[1]))      # (n,12,b-a)
        Bm=sc.transpose(0,2,1).reshape(-1,12)               # (n*(b-a),12)
        idx=np.argpartition(-Bm,8,axis=1)[:,:9]
        inc=np.repeat(INC[rows],b-a,axis=0)
        rates[a:b]=inc[np.arange(Bm.shape[0])[:,None],idx].any(1).reshape(-1,b-a).mean(0)
    return rates
def run(mkt):
    Z,CL,Z2C,INC,N,lys=H.load(mkt)
    S,LBL=H.buildS(Z,CL,N,Z2C); W=H.mk_rules(S.shape[2])
    sd=S.reshape(-1,S.shape[2]).std(0)+1e-9; Sn=S/sd; Wn=W/sd
    res={}
    for frac in (0.5,0.67):
        cut=int(N*frac)
        a=np.arange(60,cut); b=np.arange(cut,N)
        r1=rate_on(Sn,Wn,INC,a); r2=rate_on(Sn,Wn,INC,b)
        b1=int(r1.argmax()); b2=int(r2.argmax())
        lab=lambda i:' '.join(('+' if W[i][k]>0 else '−')+LBL[k] for k in np.nonzero(W[i])[0])
        res['f%.2f'%frac]=dict(cut=cut,
            best_lab=lab(b1),best_in=float(r1[b1]),best_oos=float(r2[b1]),
            rev_lab=lab(b2),rev_in=float(r2[b2]),rev_oos=float(r1[b2]))
        print('%s frac=%.2f 切点%d'%(mkt[:2],frac,cut))
        print('  前半挑 %s  前半%.2f%% → 后半%.2f%%'%(lab(b1),100*r1[b1],100*r2[b1]))
        print('  后半挑 %s  后半%.2f%% → 前半%.2f%%'%(lab(b2),100*r2[b2],100*r1[b2]))
    # 3 折：每折用其余两折挑规则，验本折
    k=3; folds=np.array_split(np.arange(60,N),k); oos=[]
    for i in range(k):
        tr=np.concatenate([folds[j] for j in range(k) if j!=i]); te=folds[i]
        r=rate_on(Sn,Wn,INC,tr); bi=int(r.argmax())
        ro=rate_on(Sn,Wn,INC,te)[bi]
        oos.append((float(r[bi]),float(ro),te[0],te[-1],bi))
        print('  折%d 训练%.2f%% → 验证%.2f%% (n=%d)'%(i+1,100*r[bi],100*ro,len(te)))
    agg=float(np.average([o[1] for o in oos],weights=[len(f) for f in folds]))
    print('  三折 OOS 加权 %.2f%%'%(100*agg))
    return dict(frac=res,threefold=dict(mean=float(agg),parts=[dict(tr=a,te=b,n=int(d-c+1)) for a,b,c,d,_ in oos]))
out={}
for m in ('mo_hist.json','hk_hist.json'):
    out[m]=run(m)
json.dump(out,open('split.json','w'),ensure_ascii=False,indent=1)
