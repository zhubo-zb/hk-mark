# -*- coding: utf-8 -*-
"""margin 阀值基线 + 扩码阶梯 + 347 判定"""
import json, collections, math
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
def LR(t): return list(np.argsort(-Pr[t])[:9])
def B(t,w=50):
    r1=np.argsort(hot(w,t)); r2=np.argsort(-Pr[t])
    k1={int(z):i for i,z in enumerate(r1)}; k2={int(z):i for i,z in enumerate(r2)}
    return sorted(range(12),key=lambda z:k1[z]+k2[z])[:9]
def PRX(t): return np.sort(Pr[t])[::-1]
def marg(t):
    p=PRX(t); return p[8]-p[9]
def run(x=0.002,trig=99,wide=9,tag=''):
    c=0;hits=0;n=0;nc=0;ret=0.0;mx=0;esc=0;recs=[]
    for t in range(100,N):
        if not POK[t]: continue
        k=wide if (trig<99 and c>=trig) else 9
        if k>9: esc+=1
        if k>9: z=list(np.argsort(-Pr[t]))[:k]
        elif marg(t)<x: z=B(t)
        else: z=LR(t)
        codes=sorted(sum([CMc[t][ORDER[i]] for i in z],[]))
        hit=NUM[t] in set(codes); nc+=len(codes);n+=1
        if hit: hits+=1;ret+=46.0/len(codes)-1.0;c=0
        else: ret-=1.0;c+=1;mx=max(mx,c)
        recs.append(dict(t=t,p=per[t],d=dates[t],z=[ORDER[i] for i in z],codes=codes,
                         sn=int(NUM[t]),sz=zods[t],hit=bool(hit),k=len(z),
                         src=('LR' if (k==9 and marg(t)>=x) else ('冷50' if k==9 else '扩%d'%k))))
    print('%-30s 中%5.2f%% 均%4.1f码 每元%+6.2f%% 最长连错%d 扩%d次'%(tag,100*hits/n,nc/n,100*ret/n,mx,esc))
    return dict(rate=hits/n,nc=nc/n,ret=ret/n,mx=mx,n=n,hits=hits,recs=recs,esc=esc,x=x,trig=trig,wide=wide)

base=run(0.002,tag='margin<0.002（36 码）')
print('\n在此基线上再扩码')
lad={}
for w in (10,11,12):
    lad[w]=run(0.002,2,w,tag='  连错2→%d肖'%w)

# 分布
def dist(recs):
    s=[];cur=0
    for r in recs:
        if r['hit']:
            if cur: s.append(cur);cur=0
        else: cur+=1
    if cur: s.append(cur)
    return dict(sorted(collections.Counter(s).items()))
print('连错分布',dist(base['recs']))

# 分段/分年
sf=[]
for a,b in [(100,599),(600,1099),(1100,1499),(1500,1899),(1900,2199),(2200,2460)]:
    sub=[r for r in base['recs'] if a<=r['t']<=b]
    sf.append(dict(a=a,b=b,n=len(sub),rate=sum(1 for r in sub if r['hit'])/len(sub)))
    print(' %d-%d 中%.2f%%'%(a,b,100*sf[-1]['rate']))
yr=[]
for yy in range(2020,2027):
    sub=[r for r in base['recs'] if int(r['d'][:4])==yy]
    mx=0;c=0
    for r in sub:
        c=c+1 if not r['hit'] else 0; mx=max(mx,c)
    yr.append(dict(y=yy,n=len(sub),rate=sum(1 for r in sub if r['hit'])/len(sub),mx=mx))
    print(' %d 中%.2f%% 最长连错%d'%(yy,100*yr[-1]['rate'],mx))

# 换榜占比与命中对比
sw=[r for r in base['recs'] if r['src']=='冷50']
print('换到冷50榜 %d 期（%.1f%%），漏率 %.2f%%'%(len(sw),100*len(sw)/len(base['recs']),100*sum(1 for r in sw if not r['hit'])/len(sw)))
lrs=[r for r in base['recs'] if r['src']=='LR']
print('留在 LR 榜 %d 期，漏率 %.2f%%'%(len(lrs),100*sum(1 for r in lrs if not r['hit'])/len(lrs)))

# 347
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
p=m.predict_proba(F)[:,1]
srt=np.argsort(-p)
mg=float(p[srt[8]]-p[srt[9]])
print('\n347 第9/10 名概率差 margin=%.5f → %s'%(mg,'用冷50榜' if mg<0.002 else '用LR榜'))
LR9=[ORDER[i] for i in srt[:9]]
h50=hot(50,N)
r1=np.argsort(h50); k1={int(z):i for i,z in enumerate(r1)}; k2={int(z):i for i,z in enumerate(srt)}
B9=[ORDER[i] for i in sorted(range(12),key=lambda z:k1[z]+k2[z])[:9]]
chosen = B9 if mg<0.002 else LR9
codes=sorted(sum([codes_map(2026)[z] for z in chosen],[]))
print('LR9 ',LR9); print('冷50',B9); print('采用',chosen,len(codes),' '.join('%02d'%c for c in codes))
print('12肖概率：',' '.join('%s%.1f'%(ORDER[srt[i]],100*p[srt[i]]) for i in range(12)))
json.dump(dict(base={k:v for k,v in base.items() if k!='recs'},
               lad={k:{kk:vv for kk,vv in v.items() if kk!='recs'} for k,v in lad.items()},
               dist=dist(base['recs']),sf=sf,yr=yr,recs=base['recs'],
               next=dict(margin=float(mg),lr9=LR9,b9=B9,chosen=chosen,codes=codes,
                         prob=[(ORDER[srt[i]],float(p[srt[i]])) for i in range(12)]),
               sw=[len(sw),sum(1 for r in sw if not r['hit'])],lr=[len(lrs),sum(1 for r in lrs if not r['hit'])],
               distL={},distB={}),
          open('thr9.json','w'),ensure_ascii=False)
print('写 thr9.json')
