# -*- coding: utf-8 -*-
"""连错 2 期就停一期：不打就不会漏。对比收益"""
import json, collections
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

def run(x=0.002,stop_at=None,skip=1,tag=''):
    c=0;skip_left=0;hits=0;n=0;nc=0;ret=0.0;mx=0;skips=0;recs=[]
    for t in range(100,N):
        if not POK[t]: continue
        z=B(t) if marg(t)<x else LR(t)
        codes=sorted(sum([CMc[t][ORDER[i]] for i in z],[]))
        if stop_at is not None and c>=stop_at:
            skips+=1; c=0
            # 停手：不计命中不计连错
            recs.append(dict(t=t,p=per[t],d=dates[t],z=[ORDER[i] for i in z],codes=codes,
                             sn=int(NUM[t]),sz=zods[t],skip=True,hit=bool(NUM[t] in set(codes)),
                             src='停手'))
            continue
        h=NUM[t] in set(codes); nc+=len(codes);n+=1
        if h: hits+=1;ret+=46.0/len(codes)-1.0;c=0
        else: ret-=1.0;c+=1;mx=max(mx,c)
        recs.append(dict(t=t,p=per[t],d=dates[t],z=[ORDER[i] for i in z],codes=codes,
                         sn=int(NUM[t]),sz=zods[t],skip=False,hit=bool(h),
                         src='LR' if marg(t)>=x else '冷50'))
    print('%-30s 下注%4d期 中%5.2f%% 均%4.1f码 每元%+6.2f%% 最长连错%d 总盈亏%+7.1f手 停手%d'
          %(tag,n,100*hits/n,nc/n,100*ret/n,mx,ret,skips))
    return dict(rate=hits/n,nc=nc/n,ret=ret/n,mx=mx,n=n,hits=hits,total=ret,skips=skips,recs=recs)

print('基准（一直打）')
base=run(tag='  阀值版 X=0.002')
print('\n连错 2 期停 1 期')
s1=run(stop_at=2,skip=1,tag='  停 1 期')
print('连错 2 期停 2 期')
s2=run(stop_at=2,skip=2,tag='  停 2 期')
print('连错 1 期停 1 期')
s3=run(stop_at=1,skip=1,tag='  连错1就停')

def dist(recs):
    s=[];cur=0
    for r in recs:
        if r['skip']: continue
        if r['hit']:
            if cur: s.append(cur);cur=0
        else: cur+=1
    if cur: s.append(cur)
    return dict(sorted(collections.Counter(s).items()))
print('分布 一直打',dist(base['recs']),'| 停1期',dist(s1['recs']))
json.dump(dict(base={k:v for k,v in base.items() if k!='recs'},s1={k:v for k,v in s1.items() if k!='recs'},
               s2={k:v for k,v in s2.items() if k!='recs'},s3={k:v for k,v in s3.items() if k!='recs'},
               dist_base=dist(base['recs']),dist_s1=dist(s1['recs']),recs=s1['recs']),
          open('exp_stop.json','w'),ensure_ascii=False)
print('写 exp_stop.json')
