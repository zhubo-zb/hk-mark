# -*- coding: utf-8 -*-
"""按赔率选肖：不是"概率最高的9肖"，而是"概率/码数最划算的9肖"（马5码，天然贵）"""
import json, itertools
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
N=len(rows); CMc=[codes_map(l) for l in lys]; ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
Pr=np.load('pr_cache.npz')['Pr']; POK=np.load('pr_cache.npz')['ok']
PC=np.load('PC.npy')
Z=np.array([ORDER.index(z) for z in zods]); NUM=np.array(nums)
COMB=list(itertools.combinations(range(12),9))
CN=np.array([[len(CMc[N-1][ORDER[i]]) for i in c] for c in COMB]).sum(1)  # 4/5 码数（用末年表，历史年表差异极小）
def hot(w,t):
    s=np.zeros(12)
    for z in Z[max(0,t-w):t]: s[z]+=1
    return s
def zs(t):
    return np.array([PC[t][CMc[t][ORDER[i]]].sum() for i in range(12)])
def pick(t,mode):
    p=Pr[t].copy(); cw=50
    r1=np.argsort(hot(cw,t)); k1={int(z):i for i,z in enumerate(r1)}
    r2=np.argsort(-p); k2={int(z):i for i,z in enumerate(r2)}
    sc=-(np.arange(12)*0+1.0)*0
    sc=np.array([-(k1[i]+k2[i]) for i in range(12)],float)  # 越大越好
    # 用名次和的 softmax 当概率
    q=np.exp(sc/2.0); q/=q.sum()
    if mode=='cost': val=np.array([q[list(c)].sum()/CN[j] for j,c in enumerate(COMB)])
    elif mode=='prob': val=np.array([q[list(c)].sum() for c in COMB])
    elif mode=='mix':
        z2=zs(t); z2=z2/z2.sum(); q2=0.5*q+0.5*z2
        val=np.array([q2[list(c)].sum()/CN[j] for j,c in enumerate(COMB)])
    else:
        z2=zs(t); z2=z2/z2.sum(); q2=0.5*q+0.5*z2
        val=np.array([q2[list(c)].sum() for c in COMB])
    return list(COMB[int(np.argmax(val))])
def ev(fn,tag):
    hits=0;n=0;nc=0;ret=0.0;mx=0;c=0
    for t in range(100,N):
        if not POK[t]: continue
        z=fn(t); codes=sorted(sum([CMc[t][ORDER[i]] for i in z],[]))
        h=NUM[t] in set(codes); nc+=len(codes);n+=1
        if h: hits+=1;ret+=46.0/len(codes)-1.0;c=0
        else: ret-=1.0;c+=1;mx=max(mx,c)
    print('%-26s 中%5.2f%% 均%4.2f码 每元%+6.2f%% 最长连错%d 保本%.2f%%'
          %(tag,100*hits/n,nc/n,100*ret/n,mx,100*nc/n/46))
    return dict(rate=hits/n,nc=nc/n,ret=ret/n,mx=mx,n=n,be=(nc/n)/46)
out={}
for m,tag in (('prob','名次和 top9（现方案）'),('cost','名次和 概率/码数'),('mix','名次和+码级 top9'),('mixcost','名次和+码级 概率/码数')):
    out[m]=ev(lambda t,m=m:pick(t,m),tag)
json.dump(out,open('exp_cost.json','w'),ensure_ascii=False)
