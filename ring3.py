# -*- coding: utf-8 -*-
"""k=9 环位：lag 曲线、分年、分割、单规则置换"""
import numpy as np,json
def load(m): return np.array([int(r['special']) for r in json.load(open(m))['draws']])
def seq(NUM,k): return (NUM-1)%k
def comp(NUM,N,k,L,start=60):
    p=seq(NUM,k); hits=[]
    cnt=np.zeros((k,k))
    for t in range(N):
        if t>=start and t>=L: hits.append((p[t]==int(cnt[p[t-L]].argmax()),t))
        if t>=L: cnt[p[t-L],p[t]]+=1
    return hits
for m in ('mo_hist.json','hk_hist.json'):
    NUM=load(m); N=len(NUM); k=9
    print('==',m)
    print('  lag   命中率     次数')
    for L in range(1,31):
        h=comp(NUM,N,k,L)
        r=np.mean([x for x,_ in h])
        print('   %2d   %5.2f%%   %d'%(L,100*r,len(h)))
    for L in (7,):
        h=comp(NUM,N,k,L); cut=N//2
        a=[x for x,t in h if t<cut]; b=[x for x,t in h if t>=cut]
        print('  L=%d 前半 %.2f%% 后半 %.2f%%'%(L,100*np.mean(a),100*np.mean(b)))
        rng=np.random.default_rng(5); rep=800; rs=[]
        for i in range(rep):
            NUMp=NUM[rng.permutation(N)]
            hh=comp(NUMp,N,k,L); rs.append(np.mean([x for x,_ in hh]))
        rs=np.array(rs); obs=np.mean([x for x,_ in h])
        med=100*np.median(rs); q95=100*np.percentile(rs,95); pp=float((rs>=obs).mean())
        print('  L=%d 单规则置换: 中位 %.2f%% p95 %.2f%% p=%.3f'%(L,med,q95,pp))
