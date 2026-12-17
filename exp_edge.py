# -*- coding: utf-8 -*-
"""漏后回归：上期漏了以后下一期是否更好？三种底榜都算"""
import json
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
N=len(rows); CMc=[codes_map(l) for l in lys]; ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
Pr=np.load('pr_cache.npz')['Pr']; POK=np.load('pr_cache.npz')['ok']
Z=np.array([ORDER.index(z) for z in zods]); NUM=np.array(nums)
def hot(w,t):
    s=np.zeros(12)
    for z in Z[max(0,t-w):t]: s[z]+=1
    return s
def B(t,w=50):
    r1=np.argsort(hot(w,t)); r2=np.argsort(-Pr[t])
    k1={int(z):i for i,z in enumerate(r1)}; k2={int(z):i for i,z in enumerate(r2)}
    return sorted(range(12),key=lambda z:k1[z]+k2[z])[:9]
def marg(t):
    p=np.sort(Pr[t])[::-1]; return float(p[8]-p[9])
seq=[]
for t in range(100,N):
    if not POK[t]: continue
    z=B(t); codes=sorted(sum([CMc[t][ORDER[i]] for i in z],[]))
    seq.append((t, NUM[t] in set(codes), len(codes)))
# 漏后/中后
for name,cond in (('上期命中后打',True),('上期漏后打',False)):
    sub=[]
    for i,(t,h,k) in enumerate(seq):
        if i==0: continue
        if seq[i-1][1]==cond: sub.append((h,k))
    n=len(sub); hits=sum(1 for h,_ in sub if h); nc=sum(k for _,k in sub)/n
    ev=sum((46.0/k-1.0) if h else -1.0 for h,k in sub)/n
    print('%s %4d 注 中%5.2f%% 均%4.1f码 每元%+6.2f%% 总盈亏%+7.1f手'%(name,n,100*hits/n,nc,100*ev,ev*n))
# 全样本
n=len(seq); hits=sum(1 for _,h,_ in seq if h); nc=sum(k for _,_,k in seq)/n
print('每一期都打 %d 注 中%.2f%% 均%.1f码 每元%+.2f%%'%(n,100*hits/n,nc,100*sum((46.0/k-1.0) if h else -1.0 for _,h,k in seq)/n))
json.dump(dict(n=n,hits=hits,nc=nc),open('exp_edge.json','w'))
