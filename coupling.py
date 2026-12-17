# -*- coding: utf-8 -*-
"""号码-期号耦合：期号与特码之间有没有"绑定"关系
   a) 差模 49、和模 49 的分布
   b) 期号尾 × 特码尾 10×10 联合表
   c) 期号模 m × 特码模 m
   d) 49 码 × 10 尾 大表的空档率（样本够不够）
   全部配置换：打乱号码序列后重算，取最大统计量做多重校正"""
import json,numpy as np
from scipy.stats import chi2
def load(m):
    d=json.load(open(m))['draws']
    return np.array([int(r['special']) for r in d]),np.array([int(r['issue'][-3:]) for r in d])
def chi(obs):
    exp=obs.sum()/obs.size
    return float(((obs-exp)**2/exp).sum())
def stats(NUM,SEQ):
    out={}
    out['diff49']=chi(np.bincount(((NUM-SEQ)%49),minlength=49)[:49].astype(float))
    out['sum49']=chi(np.bincount(((NUM+SEQ-1)%49),minlength=49).astype(float))
    t=((SEQ%10)[:,None]*10+(NUM%10)[:,None])
    out['tail10']=chi(np.bincount(t.ravel(),minlength=100).astype(float))
    t2=((SEQ%7)[:,None]*7+(NUM%7)[:,None])
    out['m7']=chi(np.bincount(t2.ravel(),minlength=49).astype(float))
    t3=((SEQ%5)[:,None]*5+(NUM%5)[:,None])
    out['m5']=chi(np.bincount(t3.ravel(),minlength=25).astype(float))
    out['tailmatch']=float(np.mean((NUM%10)==(SEQ%10)))
    out['big']=chi(np.bincount(((SEQ%10)[:,None]*49+(NUM-1)[:,None]).ravel(),minlength=490).astype(float))
    cells=((SEQ%10)*49+(NUM-1)).ravel()
    out['bigcells']=float(len(np.unique(cells)))
    return out
if __name__=='__main__':
    res={}
    for m in ('mo_hist.json','hk_hist.json'):
        NUM,SEQ=load(m); N=len(NUM)
        s=stats(NUM,SEQ)
        print('== %s N=%d'%(m,N))
        for k,v in s.items(): print('   %-10s %.3f'%(k,v))
        dfz={'diff49':48,'sum49':48,'tail10':99,'m7':48,'m5':24,'big':489}
        p={k:float(1-chi2.cdf(s[k],dfz[k])) for k in dfz}
        print('   p值:',{k:round(v,4) for k,v in p.items()})
        rng=np.random.default_rng(2026); rep=400; mx=[]
        for i in range(rep):
            NUMp=NUM[rng.permutation(N)]
            s2=stats(NUMp,SEQ)
            mx.append(min(1-chi2.cdf(s2[k],dfz[k]) for k in dfz))  # 六项里最小的 p
        mx=np.array(mx); pmin=min(1-chi2.cdf(s[k],dfz[k]) for k in dfz)
        adjp=float((mx<=pmin).mean())
        print('   多重校正：真实最小 p=%.4f  置换最小p中位 %.3f  校正后 p=%.3f'%(pmin,np.median(mx),adjp))
        res[m]=dict(stats=s,p=p,rep=rep,perm_minp=mx.tolist(),pmin=pmin,
                    adj=float((mx<=pmin).mean()),N=N)
    json.dump(res,open('coupling.json','w'),ensure_ascii=False)
