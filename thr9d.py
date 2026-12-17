# -*- coding: utf-8 -*-
"""汇总阀值页数据"""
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
def LRZ(t): return list(np.argsort(-Pr[t])[:9])
def BZ(t,w=50):
    r1=np.argsort(hot(w,t)); r2=np.argsort(-Pr[t])
    k1={int(z):i for i,z in enumerate(r1)}; k2={int(z):i for i,z in enumerate(r2)}
    return sorted(range(12),key=lambda z:k1[z]+k2[z])[:9]
def marg(t):
    p=np.sort(Pr[t])[::-1]; return float(p[8]-p[9])
def agree(t): return len(set(LRZ(t))&set(BZ(t)))
def ent(t):
    q=np.clip(Pr[t],1e-12,1); return float(-(q*np.log2(q)).sum())
def phit(t): return float(Pr[t][LRZ(t)].sum())

# 基础游走（逐期命中/漏，含阀值或无）
def walk(sel):
    c=0;hit=[];
    for t in range(100,N):
        if not POK[t]: continue
        z=sel(t); codes=sorted(sum([CMc[t][ORDER[i]] for i in z],[]))
        h=NUM[t] in set(codes)
        hit.append((t,h,c)); c=0 if h else c+1
    return hit

def stats(hit,tag):
    hits=sum(1 for _,h,_ in hit if h); n=len(hit); mx=max([c for _,_,c in hit]+[0])
    return dict(n=n,rate=hits/n,mx=mx)

lr=walk(lambda t: LRZ(t))
bz=walk(lambda t: BZ(t))
def thr(x):
    return walk(lambda t: BZ(t) if marg(t)<x else LRZ(t))
sw={}
for x in (0.0005,0.001,0.0015,0.002,0.0025,0.003,0.004):
    hits=0;n=0;nc=0;ret=0.0;mx=0;c=0;swc=0;run3=0
    for t in range(100,N):
        if not POK[t]: continue
        use=marg(t)<x
        z=BZ(t) if use else LRZ(t); swc+=1 if use else 0
        codes=sorted(sum([CMc[t][ORDER[i]] for i in z],[]))
        h=NUM[t] in set(codes); nc+=len(codes);n+=1
        if h: hits+=1;ret+=46.0/len(codes)-1.0;c=0
        else:
            ret-=1.0;c+=1;mx=max(mx,c)
            if c==3: run3+=1
    sw['%.4f'%x]=dict(x=x,rate=hits/n,nc=nc/n,ret=ret/n,mx=mx,sw=swc,run3=run3)
    print('X=%.4f 中%.2f%% 每元%+.2f%% 最长%d 换榜%d 3连%d'%(x,100*hits/n,100*ret/n,mx,swc,run3))

# 独立期望
p=1-stats(lr,'')['rate']
def exp_runs(k): return (2361-100)*p**k*(1-p)
obs3=sum(1 for i,(_,h,c) in enumerate(lr) if (not h) and c==2)   # 达到连错3的期
obs4=sum(1 for i,(_,h,c) in enumerate(lr) if (not h) and c==3)
print('p=%.4f 期望≥3连开始 %.1f 实测 %d | 期望≥4连开始 %.1f 实测 %d'%(p,exp_runs(3),obs3,exp_runs(4),obs4))

# 上期漏后的漏率
n1=[(h) for i,(_,h,c) in enumerate(lr) if i>0 and not lr[i-1][1]]
n0=[(h) for i,(_,h,c) in enumerate(lr) if i>0 and lr[i-1][1]]
print('上期漏后漏率 %.2f%% (%d期) | 上期中后 %.2f%% (%d期)'%(100*sum(1 for h in n1 if not h)/len(n1),len(n1),100*sum(1 for h in n0 if not h)/len(n0),len(n0)))

# 分箱
bins={}
def collect(key,eds):
    out=[]
    for a,b in eds:
        sub=[t for t in range(100,N) if POK[t] and a<=key(t)<b]
        m=sum(1 for t in sub if not lr[[x[0] for x in lr].index(t)][1]) if sub else 0
        out.append(dict(a=a,b=b,n=len(sub),miss=m/len(sub) if sub else 0))
    return out
Ph=[(0.70,0.74),(0.74,0.76),(0.76,0.78),(0.78,0.80),(0.80,0.82),(0.82,0.90)]
Mg=[(-1e-9,0.002),(0.002,0.005),(0.005,0.01),(0.01,0.02),(0.02,1)]
En=[(3.3,3.45),(3.45,3.5),(3.5,3.55),(3.55,3.6),(3.6,3.7)]
bins['phit']=collect(phit,Ph); bins['margin']=collect(marg,Mg); bins['ent']=collect(ent,En)
ag=[]
for k in range(6,10):
    sub=[t for t in range(100,N) if POK[t] and agree(t)==k]
    ag.append(dict(k=k,n=len(sub),miss=sum(1 for t in sub if not lr[[x[0] for x in lr].index(t)][1])/len(sub) if sub else 0))
bins['agree']=ag
# 3连清单（LR）
runs3=[]
for i,(t,h,c) in enumerate(lr):
    if (not h) and c==2:
        seq=lr[i-2:i+1]
        runs3.append(dict(end=dates[t],p=per[t],y=dates[t][:4],
                          seq=['%s 第%d期 %s' % (dates[tt][5:], per[tt], zods[tt]) for tt, _, _ in seq]))
print('3连清单 %d 条'%len(runs3))
# 4连
for i,(t,h,c) in enumerate(lr):
    if (not h) and c==3:
        print('4连:',' | '.join('%s 第%d期 开%s'%(dates[tt],per[tt],zods[tt]) for tt,_,_ in lr[i-3:i+1]))
json.dump(dict(lr=stats(lr,''),bz=stats(bz,''),sweep=sw,bins=bins,runs3=runs3,
           p=float(p),exp3=float(exp_runs(3)),exp4=float(exp_runs(4)),obs3=obs3,obs4=obs4,
           after_miss=float(sum(1 for h in n1 if not h)/len(n1)),n_after=len(n1),
           after_hit=float(sum(1 for h in n0 if not h)/len(n0)),n_ah=len(n0)),
          open('thr9d.json','w'),ensure_ascii=False)
print('写 thr9d.json')
