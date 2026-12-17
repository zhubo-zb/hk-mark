# -*- coding: utf-8 -*-
"""多环视角：把 1-49 按不同环宽切成同心环，看特码落在哪个环位，找环位序列的规律
   k = 环宽（每环 k 个码），环位 = (n-1) mod k
   探索：用历史"环位转移"预测下一期环位，命中率 vs 1/k 基线"""
import json,numpy as np
def load(m):
    d=json.load(open(m))['draws']
    return np.array([int(r['special']) for r in d])
def explore(NUM,k,L=1,start=200):
    p=(NUM-1)%k
    hits=0; tot=0
    cnt=np.zeros((k,k))
    for t in range(N):
        if t>=start:
            # 用 t 之前所有数据、以 p[t-L] 为条件
            src=p[t-L]; pred=int(cnt[src].argmax())
            hits += (p[t]==pred); tot += 1
        if t>=L: cnt[p[t-L],p[t]]+=1
    return hits/tot, 1.0/k, tot
if __name__=='__main__':
    for m in ('mo_hist.json','hk_hist.json','tw_hist.json'):
        NUM=load(m); N=len(NUM)
        print('== %s  N=%d'%(m,N))
        best=[]
        for k in range(3,13):
            for L in (1,2,3,4,5,7,10,15,20):
                if L>=k*3: continue
                r,base,n=explore(NUM,k,L)
                best.append((r/base,k,L,r,base,n))
        best.sort(reverse=True)
        for ratio,k,L,rr,base,n in best[:6]:
            print('  k=%2d L=%2d  命中 %5.2f%%  基线 %5.2f%%  倍数 %.2f  n=%d'%(k,L,100*rr,100*base,ratio,n))
