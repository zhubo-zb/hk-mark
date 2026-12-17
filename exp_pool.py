# -*- coding: utf-8 -*-
"""把 38 码池当特征：9 肖命中能不能破保本线"""
import json, collections
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
import pool1
N=len(rows); CMc=[codes_map(l) for l in lys]; ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
Pr=np.load('pr_cache.npz')['Pr']; POK=np.load('pr_cache.npz')['ok']
Z=np.array([ORDER.index(z) for z in zods]); NUM=np.array(nums)
POOL={}
for t in range(60,min(2448,N)):
    p38,_=pool1.build_pool(t)
    POOL[t]=set(p38)
def hot(w,t):
    s=np.zeros(12)
    for z in Z[max(0,t-w):t]: s[z]+=1
    return s
def ov(t):
    """每个肖的码里有多少落在 38 池"""
    s=np.zeros(12)
    p=POOL.get(t)
    if not p: return None
    for i,z in enumerate(ORDER):
        c=CMc[t][z]; s[i]=sum(1 for x in c if x in p)/len(c)
    return s
def ev(sel,tag):
    hits=0;n=0;nc=0;ret=0.0;mx=0;c=0
    for t in range(100,min(2448,N)):
        if not POK[t] or t not in POOL: continue
        z=sel(t); codes=sorted(sum([CMc[t][ORDER[i]] for i in z],[]))
        h=NUM[t] in set(codes); nc+=len(codes);n+=1
        if h: hits+=1;ret+=46.0/len(codes)-1.0;c=0
        else: ret-=1.0;c+=1;mx=max(mx,c)
    print('%-34s 中%5.2f%% 均%4.1f码 每元%+6.2f%% 最长连错%d 保本%.2f%%'
          %(tag,100*hits/n,nc/n,100*ret/n,mx,100*nc/n/46))
    return dict(rate=hits/n,nc=nc/n,ret=ret/n,mx=mx,n=n,be=(nc/n)/46)
def blend(a,cw=50):
    def f(t):
        o=ov(t)
        if o is None: return list(np.argsort(-Pr[t])[:9])
        r1=np.argsort(hot(cw,t)); r2=np.argsort(-(Pr[t]+a*o))
        k1={int(z):i for i,z in enumerate(r1)}; k2={int(z):i for i,z in enumerate(r2)}
        return sorted(range(12),key=lambda z:k1[z]+k2[z])[:9]
    return f
out={}
out['base']=ev(lambda t:list(np.argsort(-Pr[t])[:9]),'LR 九肖')
for a in (0.3,0.6,1.0,1.5):
    out['p%.1f'%a]=ev(blend(a),'Pr+%.1f·池重合 + 冷50'%a)
for a in (0.6,1.0):
    out['gp%.1f'%a]=ev(lambda t,a=a:list(np.argsort(-(Pr[t]+a*ov(t)))[:9]),'Pr+%.1f·池重合（纯）'%a)
json.dump(out,open('exp_pool.json','w'),ensure_ascii=False)
