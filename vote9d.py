# -*- coding: utf-8 -*-
"""最佳 9 肖组合（冷50 名次 + LR 名次）：分段/分年/连错/扩码阶梯/347 推荐"""
import json, collections
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
N=len(rows); ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
CMc=[codes_map(l) for l in lys]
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

def run(base9=None,trig=99,wide=9,w=50):
    streak=0;hits=0;n=0;nc=0;ret=0.0;mx=0;recs=[];esc=0
    for t in range(100,N):
        if not POK[t]: continue
        if streak>=trig and wide>9:
            z=sorted(range(12),key=lambda z:hot(w,t)[z])  # 需要扩码时按冷度高到低
            z=list(np.argsort(-Pr[t]))[:wide] if wide>=12 else sorted(range(12),key=lambda z:-Pr[t][z])[:wide]
            esc+=1
        else:
            z=B(t,w)
        codes=sorted(sum([CMc[t][ORDER[i]] for i in z],[]))
        hit=NUM[t] in set(codes); nc+=len(codes);n+=1
        if hit: hits+=1;ret+=46.0/len(codes)-1.0;streak=0
        else: ret-=1.0;streak+=1;mx=max(mx,streak)
        recs.append(dict(t=t,p=per[t],d=dates[t],z=[ORDER[i] for i in z],codes=codes,sn=int(NUM[t]),sz=zods[t],hit=bool(hit),k=len(z)))
    return dict(rate=hits/n,nc=nc/n,ret=ret/n,mx=mx,n=n,hits=hits,recs=recs,esc=esc)

main=run()
print('主方案 9肖/36码 中%.2f%% 均%.1f码 每元%+.2f%% 最长连错%d'%(100*main['rate'],main['nc'],100*main['ret'],main['mx']))
# 分段
segs=[(100,599),(600,1099),(1100,1499),(1500,1899),(1900,2199),(2200,2460)]
sf=[]
for a,b in segs:
    sub=[r for r in main['recs'] if a<=r['t']<=b]
    sf.append(dict(a=a,b=b,n=len(sub),rate=sum(1 for r in sub if r['hit'])/len(sub)))
    print(' %d-%d 期%d 中%.2f%%'%(a,b,len(sub),sf[-1]['rate']))
yr=[]
for yy in range(2020,2027):
    sub=[r for r in main['recs'] if int(r['d'][:4])==yy]
    yr.append(dict(y=yy, n=len(sub), rate=sum(1 for r in sub if r['hit'])/len(sub)))
    print(' %d 期%d 中%.2f%%'%(yy,len(sub),100*yr[-1]['rate']))
def dist(recs):
    s=[];cur=0
    for r in recs:
        if r['hit']:
            if cur: s.append(cur);cur=0
        else: cur+=1
    if cur: s.append(cur)
    return dict(sorted(collections.Counter(s).items()))
print('连错分布',dist(main['recs']))
# 阶梯
lad={}
skip=99
for wid in (10,11,12):
    lad[wid]=run(trig=2,wide=wid)
    print('连错2期后扩到%d肖(%d码): 中%.2f%% 均%.1f码 每元%+.2f%% 最长连错%d 扩%d次'
          %(wid,lad[wid]['nc']*1,100*lad[wid]['rate'],lad[wid]['nc'],100*lad[wid]['ret'],lad[wid]['mx'],lad[wid]['esc']))
# 347：用历史重建状态 + 全样本重训一份 LR，给出下一期概率
dec2=np.zeros(12); tr2=np.zeros((12,12)); ls2=[-1]*12
for t in range(1,N):
    z=ORDER.index(zods[t]); tr2[ORDER.index(zods[t-1])][z]+=1
    dec2=dec2*math.exp(-1/12.0); dec2[z]+=1; ls2[z]=t
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
m=make_pipeline(StandardScaler(),LogisticRegression(max_iter=3000,C=0.5))
m.fit(X,y)
F=feat(N,dec2,tr2,ls2,cm=codes_map(2026))
pn=m.predict_proba(F)[:,1]
h50=hot(50,N)
r1=np.argsort(h50); r2=np.argsort(-pn)
k1={int(z):i for i,z in enumerate(r1)}; k2={int(z):i for i,z in enumerate(r2)}
zs=sorted(range(12),key=lambda z:k1[z]+k2[z])[:9]
codes=sorted(sum([codes_map(2026)[ORDER[i]] for i in zs],[]))
print('347 九肖', [ORDER[i] for i in zs], len(codes), ' '.join('%02d'%c for c in codes))
# 当前连错
tail=0
for r in main['recs'][::-1]:
    if r['hit']: break
    tail+=1
print('当前连错',tail)
json.dump(dict(sf=sf,year=[{'y':y['y'],'n':y['n'],'rate':y['rate']} for y in yr],
               dist=dist(main['recs']),main={k:v for k,v in main.items() if k!='recs'},
               lad={k:{kk:vv for kk,vv in v.items() if kk!='recs'} for k,v in lad.items()},
               recs=main['recs'],next9=dict(zs=[ORDER[i] for i in zs],codes=codes),tail=tail),
          open('vote9d.json','w'),ensure_ascii=False)
print('写 vote9d.json')
