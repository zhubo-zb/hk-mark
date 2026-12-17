# -*- coding: utf-8 -*-
"""两级阶梯：9肖 → 连错2期用11肖 → 只有11肖也漏才全包。全包出现次数应当极少"""
import json, collections, math
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
N=len(rows); CMc=[codes_map(l) for l in lys]; ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
Pr=np.load('pr_cache.npz')['Pr']; POK=np.load('pr_cache.npz')['ok']
Z=np.array([ORDER.index(z) for z in zods]); NUM=np.array(nums)
def hot(w,t):
    s=np.zeros(12)
    for z in Z[max(0,t-w):t]: s[z]+=1
    return s
def LR(t): return list(np.argsort(-Pr[t])[:9])
def B(t,w=50):
    r1=np.argsort(hot(w,t)); r2=np.argsort(-Pr[t])
    k1={int(z):i for i,z in enumerate(r1)}; k2={int(z):i for i,z in enumerate(r2)}
    return sorted(range(12),key=lambda z:k1[z]+k2[z])[:9]
def marg(t):
    p=np.sort(Pr[t])[::-1]; return float(p[8]-p[9])
def top(k,t): return list(np.argsort(-Pr[t])[:k])

def run(x,tiers,tag):
    """tiers: [(连错阈值, 用几肖)] 从大到小"""
    c=0;hits=0;n=0;nc=0;ret=0.0;mx=0;cnt=collections.Counter();recs=[]
    for t in range(100,N):
        if not POK[t]: continue
        k=9
        for th,kk in tiers:
            if c>=th: k=kk
        cnt[k]+=1
        if k>9: z=top(k,t)
        elif marg(t)<x: z=B(t)
        else: z=LR(t)
        codes=sorted(sum([CMc[t][ORDER[i]] for i in z],[]))
        h=NUM[t] in set(codes); nc+=len(codes);n+=1
        if h: hits+=1;ret+=46.0/len(codes)-1.0;c=0
        else: ret-=1.0;c+=1;mx=max(mx,c)
        recs.append(dict(t=t,p=per[t],d=dates[t],k=k,z=[ORDER[i] for i in z],codes=codes,
                         sn=int(NUM[t]),sz=zods[t],hit=bool(h),
                         src=('LR' if k==9 and marg(t)>=x else ('冷50' if k==9 else '扩%d'%k))))
    print('%-40s 中%5.2f%% 均%4.1f码 每元%+6.2f%% 最长连错%d 用肖分布%s'
          %(tag,100*hits/n,nc/n,100*ret/n,mx,dict(sorted(cnt.items()))))
    return dict(rate=hits/n,nc=nc/n,ret=ret/n,mx=mx,n=n,hits=hits,recs=recs,cnt=dict(cnt),x=x,tiers=tiers)

print('两级／三级阶梯（X=0.002 阀值基线）')
r0=run(0.002,[],'  纯 9 肖')
r1=run(0.002,[(2,11)],'  9肖 → 连错2期用11肖')
r2=run(0.002,[(2,11),(3,12)],'  9肖 → 连错2用11肖 → 连错3才全包')
r3=run(0.002,[(2,10),(3,12)],'  9肖 → 连错2用10肖 → 连错3才全包')
r4=run(0.002,[(1,11)],'  连错1期用11肖')
# 分布
def dist(recs):
    s=[];cur=0
    for r in recs:
        if r['hit']:
            if cur: s.append(cur);cur=0
        else: cur+=1
    if cur: s.append(cur)
    return dict(sorted(collections.Counter(s).items()))
print('分布 纯9肖',dist(r0['recs']),'\n分布 两级',dist(r2['recs']))
# 全包那几次是何时
big=[r for r in r2['recs'] if r['k']==12]
print('全包期:',[(r['d'],r['p'],r['sz']) for r in big])
json.dump({k:{kk:vv for kk,vv in v.items() if kk!='recs'} for k,v in
           {'base':r0,'t11':r1,'t11_12':r2,'t10_12':r3,'t1_11':r4}.items()},
          open('exp_ladder.json','w'),ensure_ascii=False)
json.dump(dict(recs=r2['recs'],stats={k:v for k,v in r2.items() if k!='recs'}),open('ladder_best.json','w'),ensure_ascii=False)
