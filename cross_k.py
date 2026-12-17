# -*- coding: utf-8 -*-
"""三盘各跑「冷 w 九肖」+ 单规则置换 p（不搜索 → 无需多重校正）"""
import json
import numpy as np
ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
O={k:ORDER.index(k) for k in ORDER}
def load(fn):
    d=json.load(open(fn))['draws']
    Z=[];SP=[];DS=[]
    for r in d:
        Z.append(O[r['zodiac'][-1]]); SP.append(int(r['special'])); DS.append(r['date'])
    return np.array(Z),np.array(SP),DS
def cum(Z):
    c=np.zeros((len(Z)+1,12)); np.add.at(c,(np.arange(1,len(Z)+1),Z),1); return np.cumsum(c,axis=0)
def rate_w(Z,w,start=60):
    c=cum(Z); N=len(Z); idx=np.arange(N); lo=np.clip(idx-w,0,None)
    cnt=c[idx]-c[lo]
    sel=np.argsort(cnt,axis=1)[:,:9]          # 冷 9
    hit=(sel==Z[:,None]).any(1)
    return hit[start:].mean()
def perm_p(Z,w,rep=1000,start=60):
    N=len(Z); rng=np.random.default_rng(11); rs=np.empty(rep)
    for i in range(rep):
        rs[i]=rate_w(rng.permutation(Z),w,start)
    return rs
WS=[10,20,30,50,80,100,150,200]
out={}
for nm,fn in (('mo','mo_hist.json'),('hk','hk_hist.json')):
    Z,SP,DS=load(fn)
    print('== %s  %d 期 %s ~ %s'%(nm,len(Z),DS[0],DS[-1]))
    d={}
    for w in WS:
        r=rate_w(Z,w); ps=perm_p(Z,w,600)
        p=float((ps>=r).mean())
        d[w]=dict(rate=float(r),perm_mean=float(ps.mean()),perm_p95=float(np.percentile(ps,95)),p=p)
        print('  w=%3d 冷9 %.2f%%  置换均值 %.2f%%  95分位 %.2f%%  p=%.3f'%(w,100*r,100*ps.mean(),100*np.percentile(ps,95),p))
    out[nm]=d
json.dump(out,open('cross_k.json','w'),ensure_ascii=False)
