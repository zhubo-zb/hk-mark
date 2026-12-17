# -*- coding: utf-8 -*-
"""不同码数下的样本外命中率 vs 保本线：押少码能不能变成正期望"""
import numpy as np,json
import hksl as H
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
def zcounts(mkt):
    d=json.load(open(mkt))['draws']
    cm=[codes_map(int(r['date'][:4])) for r in d]
    return np.array([[len(c[z]) for z in ORDER] for c in cm])
def run(mkt,K=3):
    Z,CL,Z2C,INC,N,lys=H.load(mkt)
    S,LBL=H.buildS(Z,CL,N,Z2C); W=H.mk_rules(S.shape[2])
    sd=S.reshape(-1,S.shape[2]).std(0)+1e-9; Sn=S/sd; Wn=W/sd
    CNT=zcounts(mkt)
    folds=np.array_split(np.arange(60,N),K)
    KS=[8,12,16,20,24,28,32,36,40]
    out={k:[] for k in KS}
    for i in range(K):
        tr=np.concatenate([folds[j] for j in range(K) if j!=i]); te=folds[i]
        # 训练段挑规则（批量）
        R=len(W); rates=np.zeros(R); B=200
        for a in range(0,R,B):
            b=min(a+B,R)
            sc=np.tensordot(Sn[tr],Wn[a:b],axes=([2],[1]))
            Bm=sc.transpose(0,2,1).reshape(-1,12)
            idx=np.argpartition(-Bm,8,axis=1)[:,:9]
            inc=np.repeat(INC[tr],b-a,axis=0)
            rates[a:b]=inc[np.arange(Bm.shape[0])[:,None],idx].any(1).reshape(-1,b-a).mean(0)
        bi=int(rates.argmax())
        # 验证段：该规则打分 → 按分数累加码数
        sc=Sn[te]@Wn[bi]   # (n,12)
        order=np.argsort(-sc,axis=1)
        cnt_take=np.cumsum(np.take_along_axis(CNT[te],order,axis=1),axis=1)
        for k in KS:
            m=cnt_take>=k
            first=np.argmax(m,axis=1)          # 需要几个肖才凑够 k
            take=np.zeros(order.shape,dtype=bool)
            take[np.arange(len(te))[:,None],order]=np.arange(12)[None,:]<=(first[:,None])
            out[k].append(take[np.arange(len(te)),Z[te]])
    res={}
    for k in KS:
        h=np.concatenate(out[k]); res[k]=dict(rate=float(h.mean()),n=int(len(h)),be=float(k/46.0),
          ev=float(h.mean()*46-k))
    return res
o={}
for m in ('mo_hist.json','hk_hist.json'):
    r=run(m)
    print('==',m)
    for k,v in r.items():
        print('  %2d码  OOS %.2f%%  保本 %.2f%%  %s  每%s元期望 %+.2f'%(k,100*v['rate'],100*v['be'],
              '✅' if v['rate']>v['be'] else '✗',k, v['ev']))
    o[m]=r
json.dump(o,open('kmap.json','w'),ensure_ascii=False,indent=1)
