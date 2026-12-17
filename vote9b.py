# -*- coding: utf-8 -*-
"""9 肖固定：①冷度法各窗口 ②与 LR 概率融合（α 扫描 / 名次和） ③连错后改榜（仍 9 肖）"""
import json, collections
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
N=len(rows); ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
CMc=[codes_map(l) for l in lys]
Pr=np.load('pr_cache.npz')['Pr']
Z=np.array([ ['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪'].index(z) for z in zods])
NUM=np.array(nums)

def hot(w,t):
    s=np.zeros(12)
    for z in Z[max(0,t-w):t]: s[z]+=1
    return s

def norm(s):
    s=np.asarray(s,float); r=s.max()-s.min()
    return (s-s.mean())/(r if r>1e-9 else 1)

def ev(keep,tag,rows_out=False):
    hits=0;n=0;nc=0;ret=0.0;mx=0;cur=0;recs=[]
    for t in range(100,N):
        codes=sorted(sum([CMc[t][ORDER[i]] for i in keep[t]],[]))
        hit=NUM[t] in set(codes); nc+=len(codes); n+=1
        if hit: hits+=1;ret+=46.0/len(codes)-1.0;cur=0
        else: ret-=1.0;cur+=1;mx=max(mx,cur)
        recs.append(dict(t=t,p=per[t],d=dates[t],z=keep[t],codes=codes,sn=int(NUM[t]),sz=zods[t],hit=bool(hit)))
    print('%-26s 中%5.2f%% 均%4.1f码 每元%+6.2f%% 最长连错%d'%(tag,100*hits/n,nc/n,100*ret/n,mx))
    return dict(rate=hits/n,nc=nc/n,ret=ret/n,mx=mx,n=n,hits=hits,recs=recs,tag=tag)

res={}
print('①冷度法（剔除最近最热的 3 肖）')
for w in (5,10,20,30,50,100):
    keep={t:list(np.argsort(hot(w,t)))[:9] for t in range(100,N)}
    res['冷%d'%w]=ev(keep,'冷%d'%w)

print('\n②冷10 与 LR 融合')
for a in (0,0.2,0.35,0.5,0.65,0.8,1.0):
    keep={t:list(np.argsort(-((1-a)*norm(Pr[t])-a*norm(hot(10,t)))))[:9] for t in range(100,N)}
    res['融合a%.2f'%a]=ev(keep,'rank融合 α=%.2f'%a)

# 名次和（冷10 名次 + LR 名次，取名次和最小 9）
print('\n③名次和：冷10 名次 + LR 名次')
for w in (10,20,30,50):
    keep={}
    for t in range(100,N):
        r1=np.argsort(hot(w,t)); r2=np.argsort(-Pr[t])
        rk1={int(z):i for i,z in enumerate(r1)}; rk2={int(z):i for i,z in enumerate(r2)}
        keep[t]=sorted(range(12),key=lambda z:rk1[z]+rk2[z])[:9]
    res['名次和冷%d'%w]=ev(keep,'名次和 冷%d+LR'%w)

# 多窗口冷度合并
print('\n④多窗口冷度合并')
for ws in [(5,10,20),(10,30),(10,20,30,50),(5,10,20,30,50,100)]:
    keep={t:list(np.argsort(sum(-norm(hot(w,t)) for w in ws)))[:9] for t in range(100,N)}
    res['冷并%s'%('+'.join(map(str,ws)))]=ev(keep,'冷合并 %s'%str(ws))

json.dump({k:{kk:vv for kk,vv in v.items() if kk!='recs'} for k,v in res.items()},
          open('vote9b.json','w'),ensure_ascii=False)
print('\n写 vote9b.json')
