# -*- coding: utf-8 -*-
"""矩阵视角：49 码排 7x7，测"上期落点 + 固定偏移 / 镜像 / 转置" 的命中率"""
import numpy as np,json
def load(m): return np.array([int(r['special']) for r in json.load(open(m))['draws']])
def cell(n): return ((n-1)//7,(n-1)%7)
def num(r,c): return r*7+c+1
def offpred(n,dr,dc):
    r,c=cell(n); return num((r+dr)%7,(c+dc)%7)
def mirror(n,mode):
    r,c=cell(n)
    if mode=='T': r,c=c,r
    elif mode=='M': r,c=r,6-c
    elif mode=='V': r,c=6-r,c
    elif mode=='180': r,c=6-r,6-c
    elif mode=='D1': r,c=c,r if False else (c,r)
    elif mode=='D2': r,c=6-c,6-r
    return num(r,c)
for m in ('mo_hist.json','hk_hist.json'):
    NUM=load(m); N=len(NUM)
    print('== %s N=%d  单码基线 %.2f%%  保本 %.2f%%'%(m,N,100/49,100/46))
    rows=[]
    for dr in range(-6,7):
        for dc in range(-6,7):
            if dr==0 and dc==0: continue
            hit=np.mean([offpred(NUM[t-1],dr,dc)==NUM[t] for t in range(1,N)])
            rows.append((hit,dr,dc))
    rows.sort(reverse=True)
    for h,dr,dc in rows[:6]:
        print('   偏移(%+d,%+d) 命中 %5.2f%%  倍数 %.2f'%(dr,dc,100*h,h*49))
    for mode in ('T','M','V','180','D2'):
        h=np.mean([mirror(NUM[t-1],mode)==NUM[t] for t in range(1,N)])
        print('   镜像 %-3s 命中 %5.2f%%'%(mode,100*h))
    # 同列 / 同行 / 对角延续
    same_col=np.mean([cell(NUM[t-1])[1]==cell(NUM[t])[1] for t in range(1,N)])
    same_row=np.mean([cell(NUM[t-1])[0]==cell(NUM[t])[0] for t in range(1,N)])
    dd=np.mean([abs(cell(NUM[t-1])[0]-cell(NUM[t])[0])==abs(cell(NUM[t-1])[1]-cell(NUM[t])[1]) for t in range(1,N)])
    print('   同列 %.2f%% (7/49=14.29)  同行 %.2f%%  同对角 %.2f%%'%(100*same_col,100*same_row,100*dd))
