# -*- coding: utf-8 -*-
"""在“最长连错必须=2”的约束下，比几种熔断的成本"""
import json
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
N=len(rows); ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
CMc=[codes_map(l) for l in lys]
Pr=np.load('pr_cache.npz')['Pr']; ok=np.load('pr_cache.npz')['ok']

def run(steps, tag, base=9):
    """steps: [(连错期数阈值, 用几肖)]，取满足条件里阈值最大的"""
    streak=0; hits=0;n=0;nc=0;ret=0.0;mx=0
    cnt={}
    for t in range(100,N):
        if not ok[t]: continue
        k=base
        for th,kk in steps:
            if streak>=th: k=kk
        cnt[k]=cnt.get(k,0)+1
        zs=[ORDER[i] for i in np.argsort(-Pr[t])[:k]]
        codes=sorted(sum([CMc[t][z] for z in zs],[]))
        hit=nums[t] in set(codes); nc+=len(codes);n+=1
        if hit: hits+=1;ret+=46.0/len(codes)-1.0;streak=0
        else: ret-=1.0;streak+=1;mx=max(mx,streak)
    print('%-22s 中%5.2f%% 均%4.1f码 每元%+6.2f%% 最长连错%d 用肖次数%s'
          %(tag,100*hits/n,nc/n,100*ret/n,mx,dict(sorted(cnt.items()))))
    return dict(rate=hits/n,nc=nc/n,ret=ret/n,mx=mx,cnt=cnt)

r=[('只2错→全肖', [(2,12)]),
   ('1错→11肖,2错→全肖', [(1,11),(2,12)]),
   ('1错→10肖,2错→全肖', [(1,10),(2,12)]),
   ('1错→11肖,2错→11肖', [(1,11),(2,11)])]
out={}
for tag,st in r: out[tag]=run(st,tag)
json.dump(out,open('zod_break3.json','w'),ensure_ascii=False)
