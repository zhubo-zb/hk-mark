# -*- coding: utf-8 -*-
"""出厂检验：任何新规则先过这一关
用法：
  python3 gate.py --market mo --rules cold:10,cold:50,hot:20
  python3 gate.py --market hk --rules cold:100 --rep 1000
规则写法：cold:w（取冷 w 期九肖）/ hot:w（取热） / mix:cold w + hot v
输出：实测命中、置换均值、置换 95 分位、p 值、结论（过 / 不过）
"""
import argparse,json
import numpy as np
ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']; OI={z:i for i,z in enumerate(ORDER)}
def load(m):
    fn={'mo':'mo_hist.json','hk':'hk_hist.json','tw':'tw_hist.json'}[m]
    d=json.load(open(fn))['draws']
    Z=np.array([OI[r['zodiac'][-1]] for r in d]); return Z
def cum(Z):
    c=np.zeros((len(Z)+1,12)); np.add.at(c,(np.arange(1,len(Z)+1),Z),1); return np.cumsum(c,axis=0)
def score(Z,rule,idx):
    """rule -> (N,12) 分数，越大越优先"""
    c=cum(Z); w=int(rule.split(':')[1]); lo=np.clip(idx-w,0,None)
    cnt=c[idx]-c[lo]
    return -cnt if rule.startswith('cold') else cnt
def rate(Z,rules,start=60,rep=600,seed=11):
    N=len(Z); idx=np.arange(N)
    sc=[score(Z,r,idx) for r in rules]
    tot=sum(s/s.std() for s in sc)
    sel=np.argsort(-tot,axis=1)[:,:9]
    hit=(sel==Z[:,None]).any(1)
    obs=hit[start:].mean()
    rng=np.random.default_rng(seed); rs=np.empty(rep)
    for i in range(rep):
        Zp=rng.permutation(Z)
        sc=[score(Zp,r,idx) for r in rules]; tot=sum(s/s.std() for s in sc)
        sel=np.argsort(-tot,axis=1)[:,:9]
        rs[i]=((sel==Zp[:,None]).any(1))[start:].mean()
    return obs,rs
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--market',default='mo')
    ap.add_argument('--rules',default='cold:10')
    ap.add_argument('--rep',type=int,default=600)
    a=ap.parse_args(); Z=load(a.market)
    rules=a.rules.split(',')
    obs,rs=rate(Z,rules,rep=a.rep)
    p=float((rs>=obs).mean())
    print('盘=%s 期数=%d 规则=%s'%(a.market,len(Z),a.rules))
    print('  实测 %.2f%%  置换均值 %.2f%%  95分位 %.2f%%  p=%.3f  →  %s'
          %(100*obs,100*rs.mean(),100*np.percentile(rs,95),p,'过' if p<0.05 else '不过'))
if __name__=='__main__': main()
