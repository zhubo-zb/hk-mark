# -*- coding: utf-8 -*-
"""停手规则 × 不同底榜，按“连续亏损注数（停手断开）”计连错"""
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
def pick(rule,t):
    if rule=='LR': return LR(t)
    if rule=='B': return B(t)
    return B(t) if marg(t)<0.002 else LR(t)

def run(rule,stop_at=None,tag=''):
    c=0;hits=0;n=0;nc=0;ret=0.0;mx=0;skips=0;recs=[]
    for t in range(100,N):
        if not POK[t]: continue
        z=pick(rule,t); codes=sorted(sum([CMc[t][ORDER[i]] for i in z],[]))
        hit=NUM[t] in set(codes)
        if stop_at is not None and c>=stop_at:
            skips+=1; c=0
            recs.append(dict(t=t,p=per[t],d=dates[t],z=[ORDER[i] for i in z],codes=codes,
                             sn=int(NUM[t]),sz=zods[t],skip=True,hit=bool(hit),k=len(z)))
            continue
        n+=1;nc+=len(codes)
        if hit: hits+=1;ret+=46.0/len(codes)-1.0;c=0
        else: ret-=1.0;c+=1;mx=max(mx,c)
        recs.append(dict(t=t,p=per[t],d=dates[t],z=[ORDER[i] for i in z],codes=codes,
                         sn=int(NUM[t]),sz=zods[t],skip=False,hit=bool(hit),k=len(z)))
    seq=[];cur=0
    for r in recs:
        if r['skip']:
            if cur: seq.append(cur);cur=0
            continue
        if r['hit']:
            if cur: seq.append(cur);cur=0
        else: cur+=1
    if cur: seq.append(cur)
    dd=dict(sorted(collections.Counter(seq).items()))
    print('%-32s 下注%4d 中%5.2f%% 每元%+6.2f%% 最长连亏%d 总盈亏%+7.1f手 停手%d 分布%s'
          %(tag,n,100*hits/n,100*ret/n,mx,ret,skips,dd))
    return dict(rate=hits/n,nc=nc/n,ret=ret/n,mx=mx,n=n,hits=hits,total=ret,skips=skips,recs=recs,dist=dd)

print('三种底榜 × 停手规则')
res={}
for rule,rn in (('LR','LR榜'),('B','冷50榜'),('X','阀值榜')):
    res[rn+'·一直打']=run(rule,None,rn+' 一直打')
    res[rn+'·连错2停1']=run(rule,2,rn+' 连错2停1')
print()
for rule,rn in (('X','阀值榜'),):
    res[rn+'·连错1停1']=run(rule,1,rn+' 连错1停1')
json.dump({k:{kk:vv for kk,vv in v.items() if kk!='recs'} for k,v in res.items()},open('exp_stop2.json','w'),ensure_ascii=False)
best=res['阀值榜·连错2停1']
json.dump(dict(stats={k:v for k,v in best.items() if k!='recs'},recs=best['recs'],
               others={k:{kk:vv for kk,vv in v.items() if kk!='recs'} for k,v in res.items()}),
          open('stop_best.json','w'),ensure_ascii=False)
