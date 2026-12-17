# -*- coding: utf-8 -*-
"""阀值实验：什么条件下换榜／换法，能少漏、断连错？"""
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
def LR(t,k=9): return list(np.argsort(-Pr[t])[:k])
def B(t,k=9,w=50):
    r1=np.argsort(hot(w,t)); r2=np.argsort(-Pr[t])
    k1={int(z):i for i,z in enumerate(r1)}; k2={int(z):i for i,z in enumerate(r2)}
    return sorted(range(12),key=lambda z:k1[z]+k2[z])[:k]
def COLD(t,w=10,k=9): return list(np.argsort(hot(w,t))[:k])

def stat(sel,tag):
    hits=0;n=0;nc=0;ret=0.0;mx=0;cur=0;sw=0
    for t in range(100,N):
        if not POK[t]: continue
        z=sel(t); sw+=1 if z.get('sw') else 0
        zi=z['z']
        codes=sorted(sum([CMc[t][ORDER[i]] for i in zi],[]))
        hit=NUM[t] in set(codes); nc+=len(codes);n+=1
        if hit: hits+=1;ret+=46.0/len(codes)-1.0;cur=0
        else: ret-=1.0;cur+=1;mx=max(mx,cur)
    print('%-34s 中%5.2f%% 均%4.1f码 每元%+6.2f%% 最长连错%d 换榜%d次'%(tag,100*hits/n,nc/n,100*ret/n,mx,sw))
    return dict(rate=hits/n,nc=nc/n,ret=ret/n,mx=mx,sw=sw,n=n)

def mk(L,alt,cond):
    def sel(t):
        if cond(t): return dict(z=alt(t),sw=1)
        return dict(z=L(t),sw=0)
    return sel

def agree(t): return len(set(LR(t))&set(B(t)))
def phit(t): return float(Pr[t][LR(t)].sum())
def marg(t):
    p=np.sort(Pr[t])[::-1]; return p[8]-p[9]
def ent(t):
    q=np.clip(Pr[t],1e-12,1); return float(-(q*np.log2(q)).sum())

print('基准')
stat(lambda t:dict(z=LR(t)),'LR 九肖')
stat(lambda t:dict(z=B(t)),'冷50+LR 九肖')

print('\nA. 分歧阀值：两榜重合 ≤x 时改用冷50版')
for x in (6,7,8):
    stat(mk(LR,B,lambda t,x=x: agree(t)<=x),'agree<=%d → 冷50版'%x)
print('\nB. 置信阀值：自估命中概率 <x 时换榜')
for x in (0.755,0.77):
    stat(mk(LR,B,lambda t,x=x: phit(t)<x),'phit<%.3f → 冷50版'%x)
    stat(mk(LR,COLD,lambda t,x=x: phit(t)<x),'phit<%.3f → 冷10版'%x)
print('\nC. 概率平坦阀值：第9/第10名差 <x 时换榜')
for x in (0.002,0.005):
    stat(mk(LR,B,lambda t,x=x: marg(t)<x),'margin<%.3f → 冷50版'%x)
print('\nD. 概率发散阀值：熵 >x 时换榜')
for x in (3.5,3.55):
    stat(mk(LR,B,lambda t,x=x: ent(t)>x),'ent>%.2f → 冷50版'%x)
print('\nE. 组合阀值')
stat(mk(LR,B,lambda t: agree(t)<=7 and marg(t)<0.005),'agree<=7 且 margin<0.005')
stat(mk(LR,B,lambda t: agree(t)<=7 and phit(t)<0.77),'agree<=7 且 phit<0.77')
print('\nF. 连错阀值（仍 9 肖）')
for trig in (1,2):
    for alt,nm in ((B,'冷50版'),(COLD,'冷10版')):
        def sel(t,trig=trig,alt=alt):
            return dict(z=alt(t),sw=1)  # 占位，下面重算
        # 需要状态：用跑一遍的方式
        pass
def streak_rule(alt,trig,tag):
    cur=0;hits=0;n=0;nc=0;ret=0.0;mx=0;sw=0
    for t in range(100,N):
        if not POK[t]: continue
        if cur>=trig:
            z=alt(t); sw+=1
        else:
            z=LR(t)
        codes=sorted(sum([CMc[t][ORDER[i]] for i in z],[]))
        hit=NUM[t] in set(codes); nc+=len(codes);n+=1
        if hit: hits+=1;ret+=46.0/len(codes)-1.0;cur=0
        else: ret-=1.0;cur+=1;mx=max(mx,cur)
    print('%-34s 中%5.2f%% 均%4.1f码 每元%+6.2f%% 最长连错%d 换榜%d次'%(tag,100*hits/n,nc/n,100*ret/n,mx,sw))
    return dict(rate=hits/n,nc=nc/n,ret=ret/n,mx=mx,sw=sw)
for trig in (1,2):
    streak_rule(B,trig,'连错%d期→冷50版'%trig)
    streak_rule(COLD,trig,'连错%d期→冷10版'%trig)
