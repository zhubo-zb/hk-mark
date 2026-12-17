# -*- coding: utf-8 -*-
"""环位与矩阵：全搜索 + 置换 + 分割复现"""
import json,numpy as np
def load(m):
    return np.array([int(r['special']) for r in json.load(open(m))['draws']])
KS=list(range(3,13)); LAGS=[1,2,3,4,5,6,7,8,10,12,15,20]
def rate(NUM,k,L,start=200):
    p=(NUM-1)%k; N=len(NUM); cnt=np.zeros((k,k)); hits=[]
    for t in range(N):
        if t>=start and t>=L:
            s=p[t-L]; hits.append(p[t]==int(cnt[s].argmax()))
        if t>=L:
            cnt[p[t-L],p[t]]+=1
    return (float(np.mean(hits)) if hits else 0.0),len(hits)
def best(NUM,start=200):
    rs={}
    for k in KS:
        for L in LAGS:
            if L>=k*3: continue
            r,n=rate(NUM,k,L,start)
            rs[(k,L)]=r
    key=max(rs,key=lambda x:rs[x])
    return key[0],key[1],rs[key]
def main():
    for m in ('mo_hist.json','hk_hist.json'):
        NUM=load(m); N=len(NUM)
        k,L,r=best(NUM)
        print('== %s N=%d'%(m,N))
        print('   最优 k=%d L=%d  命中 %.2f%%  基线 %.2f%%'%(k,L,100*r,100/k))
        REP=200; rng=np.random.default_rng(31); rs=np.empty(REP)
        for i in range(REP):
            NUMp=NUM[rng.permutation(N)]
            rs[i]=best(NUMp)[2]
        p=float((rs>=r).mean())
        print('   置换 中位 %.2f%% p95 %.2f%% max %.2f%% p=%.3f'%(100*np.median(rs),100*np.percentile(rs,95),100*rs.max(),p))
        cut=N//2
        kk,LL,_=best(NUM[:cut],100)
        r2,n2=rate(NUM,kk,LL,start=cut)
        print('   前段挑 k=%d L=%d → 后段 %.2f%% (基线 %.2f%%)'%(kk,LL,100*r2,100/kk))
        for k2 in (5,7,9,11):
            c=[len([x for x in range(1,50) if (x-1)%k2==r0]) for r0 in range(k2)]
            print('   k=%d 单环位 %d~%d 码 平均保本 %.2f%%'%(k2,min(c),max(c),100*np.mean(c)/46))
        rk9=nk9=None
        f9,_=rate(NUM,9,7,start=200)
        print('   固定 k=9 L=7 全段 %.2f%% (保本 %.2f%%)'%(100*f9,100*np.mean([len([x for x in range(1,50) if (x-1)%9==r0]) for r0 in range(9)])/46))
if __name__=='__main__': main()
