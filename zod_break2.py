# -*- coding: utf-8 -*-
import json, collections
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
N=len(rows)
ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
CMc=[codes_map(l) for l in lys]
Pr=np.load('pr_cache.npz')['Pr']; ok=np.load('pr_cache.npz')['ok']

def run(base=9,trig=2,wide=12):
    streak=0;esc=0;mx=0;hits=0;n=0;nc=0;ret=0.0;recs=[]
    for t in range(100,N):
        if not ok[t]: continue
        k=wide if streak>=trig else base
        if streak>=trig: esc+=1
        zs=[ORDER[i] for i in np.argsort(-Pr[t])[:k]]
        codes=sorted(sum([CMc[t][z] for z in zs],[]))
        hit=nums[t] in set(codes); nc+=len(codes); n+=1
        if hit: hits+=1;ret+=46.0/len(codes)-1.0;streak=0
        else: ret-=1.0;streak+=1;mx=max(mx,streak)
        recs.append(dict(t=t,p=per[t],d=dates[t],k=k,codes=codes,sn=nums[t],sz=zods[t],hit=hit))
    return dict(rate=hits/n,nc=nc/n,ret=ret/n,mx=mx,esc=esc,n=n,hits=hits,recs=recs)

def dist(recs):
    s=[];cur=0
    for r in recs:
        if r['hit']:
            if cur: s.append(cur);cur=0
        else: cur+=1
    if cur: s.append(cur)
    return dict(sorted(collections.Counter(s).items()))

base=run(9,99,9); rule=run(9,2,12)
print('九肖  ', '中%.2f%% 每元%+.2f%% 最长连错%d'%(100*base['rate'],100*base['ret'],base['mx']))
print('熔断  ', '中%.2f%% 每元%+.2f%% 最长连错%d 扩期%d'%(100*rule['rate'],100*rule['ret'],rule['mx'],rule['esc']))
print('分布 九肖', dist(base['recs']), '| 熔断', dist(rule['recs']))
yr=[]
for y in range(2020,2027):
    sub=[r for r in rule['recs'] if int(r['d'][:4])==y]
    h=sum(1 for r in sub if r['hit']); e=sum(1 for r in sub if r['k']==12)
    mx=0;cur=0
    for r in sub:
        cur=cur+1 if not r['hit'] else 0; mx=max(mx,cur)
    yr.append(dict(y=y,n=len(sub),h=h,esc=e,mx=mx,rate=h/len(sub)))
    print(' %d 期%d 中%.2f%% 扩期%d 最长连错%d'%(y,len(sub),100*h/len(sub),e,mx))
# 当期状态
tail=0
for r in rule['recs'][::-1]:
    if r['hit']: break
    tail+=1
print('截至346期当前连错',tail,'→ 347期用', 12 if tail>=2 else 9,'肖')
json.dump(dict(base=dict(rate=base['rate'],nc=base['nc'],ret=base['ret'],mx=base['mx'],n=base['n'],hits=base['hits']),
               rule=dict(rate=rule['rate'],nc=rule['nc'],ret=rule['ret'],mx=rule['mx'],esc=rule['esc'],n=rule['n'],hits=rule['hits']),
               dist0=dist(base['recs']),dist1=dist(rule['recs']),year=yr,recs=rule['recs'],tail=tail),
          open('zod_break2.json','w'),ensure_ascii=False)
print('写 zod_break2.json')
