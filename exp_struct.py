# -*- coding: utf-8 -*-
"""9 肖 36 码不动，改“怎么挑这 9 肖”：结构约束（段/波色/尾/间隔）能不能少漏、断连错"""
import json, itertools, collections
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
N=len(rows); CMc=[codes_map(l) for l in lys]; ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
Pr=np.load('pr_cache.npz')['Pr']; POK=np.load('pr_cache.npz')['ok']
Z=np.array([ORDER.index(z) for z in zods]); NUM=np.array(nums)
RED={1,2,7,8,12,13,18,19,23,24,29,30,34,35,40,45,46}
BLUE={3,4,9,10,14,15,20,25,26,31,36,37,41,42,47,48}
def col(n): return 0 if n in RED else (1 if n in BLUE else 2)
def seg(n): return (n-1)//7
def tail(n): return n%10

LY=sorted(set(lys))
MASK={}
for y in LY:
    cm=codes_map(y)
    for z in ORDER:
        m=0
        for n in cm[z]: m|=1<<n
        MASK[(y,z)]=m
SEGIDX=[[n for n in range(1,50) if seg(n)==s] for s in range(7)]
COLIDX={c:[n for n in range(1,50) if col(n)==c] for c in range(3)}
TAILIDX={t:[n for n in range(1,50) if tail(n)==t] for t in range(10)}

def hot(w,t):
    s=np.zeros(12)
    for z in Z[max(0,t-w):t]: s[z]+=1
    return s
def base_score(t):
    """概率 + 冷50 名次和，转成分数（越高越好）"""
    h=hot(50,t); r1=np.argsort(h); r2=np.argsort(-Pr[t])
    k1={int(z):i for i,z in enumerate(r1)}; k2={int(z):i for i,z in enumerate(r2)}
    return np.array([-(k1[z]+k2[z]) for z in range(12)],float)

COMB=list(itertools.combinations(range(12),9))

def sel(t,lam=0.0,mode='none',sc=None):
    sc=base_score(t) if sc is None else sc
    y=lys[t]; best=None; bm=-1e9
    for c in COMB:
        m=0
        for i in c: m|=MASK[(y,ORDER[i])]
        s=sc[list(c)].sum()
        if mode=='seg':   # 7 段必须全覆盖
            if any((m & sum(1<<n for n in SEGIDX[k]))==0 for k in range(7)): continue
        elif mode=='col': # 每波色 ≥9 码
            if any(bin(m & sum(1<<n for n in COLIDX[c2])).count('1')<9 for c2 in range(3)): continue
        elif mode=='tail':# 尾数至少覆盖 7 种
            if sum(1 for k in range(10) if m & sum(1<<n for n in TAILIDX[k]))<7: continue
        elif mode=='seg8':# 单段码数 ≤6
            if any(bin(m & sum(1<<n for n in SEGIDX[k])).count('1')>6 for k in range(7)): continue
        if lam and mode=='none':
            sp=sum(1 for k in range(7) if m & sum(1<<n for n in SEGIDX[k]))
            tl=sum(1 for k in range(10) if m & sum(1<<n for n in TAILIDX[k]))
            s=s+lam*(sp+tl)
        if s>bm: bm=s; best=c
    return list(best)

def bench(fn,tag):
    hits=0;n=0;nc=0;ret=0.0;mx=0;c=0
    for t in range(100,N):
        if not POK[t]: continue
        z=fn(t); codes=sorted(sum([CMc[t][ORDER[i]] for i in z],[]))
        h=NUM[t] in set(codes); nc+=len(codes);n+=1
        if h: hits+=1;ret+=46.0/len(codes)-1.0;c=0
        else: ret-=1.0;c+=1;mx=max(mx,c)
    print('%-34s 中%5.2f%% 均%4.1f码 每元%+6.2f%% 最长连错%d'%(tag,100*hits/n,nc/n,100*ret/n,mx))
    return dict(rate=hits/n,nc=nc/n,ret=ret/n,mx=mx,n=n)

print('枚举 220 种 9 肖组合 × 2361 期，先跑基准（纯分数最大，无约束）')
bench(lambda t: sel(t),'基准 分数最大（=冷50+LR）')
print('\n结构约束')
bench(lambda t: sel(t,mode='seg'),'7 段全覆盖')
bench(lambda t: sel(t,mode='tail'),'尾数 ≥7 种')
bench(lambda t: sel(t,mode='seg8'),'单段 ≤6 码')
bench(lambda t: sel(t,mode='col'),'每波色 ≥9 码')
print('\n软约束（λ 加分）')
for lam in (0.05,0.1,0.2):
    bench(lambda t,lam=lam: sel(t,lam=lam),'λ=%.2f 段+尾加分'%lam)
