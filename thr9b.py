# -*- coding: utf-8 -*-
"""阀值细化 + 拼榜 + 组合，目标：仍 9 肖/36 码，最长连错压到 2"""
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
def marg(t):
    p=np.sort(Pr[t])[::-1]; return p[8]-p[9]
def agree(t): return len(set(LR(t))&set(B(t)))

def bench(sel,tag):
    hits=0;n=0;nc=0;ret=0.0;mx=0;cur=0;seq=[]
    for t in range(100,N):
        if not POK[t]: continue
        z=sel(t)
        codes=sorted(sum([CMc[t][ORDER[i]] for i in z],[]))
        hit=NUM[t] in set(codes); nc+=len(codes);n+=1
        if hit: hits+=1;ret+=46.0/len(codes)-1.0;cur=0
        else: ret-=1.0;cur+=1;mx=max(mx,cur);seq.append(cur)
    d=collections.Counter([s for s in seq if s>0])
    print('%-30s 中%5.2f%% 均%4.1f码 每元%+6.2f%% 最长连错%d  3连%d次'%(tag,100*hits/n,nc/n,100*ret/n,mx,d.get(3,0)))
    return dict(rate=hits/n,nc=nc/n,ret=ret/n,mx=mx,run3=d.get(3,0),n=n)

print('基准')
bench(LR,'LR 九肖'); bench(B,'冷50+LR 九肖')

print('\nmargin 阀值扫描（<X 改用冷50版）')
for x in (0.0005,0.001,0.0015,0.002,0.003,0.004):
    bench(lambda t,x=x: B(t) if marg(t)<x else LR(t),'margin<%.4f'%x)

print('\n拼榜：LR 前5 + 冷50版前4（去重补足 9）')
def mix54(t,a=5,b=4):
    z=LR(t)[:a]
    for i in B(t):
        if i not in z: z.append(i)
        if len(z)>=9: break
    return z[:9]
bench(lambda t: mix54(t),'LR5+冷4')
bench(lambda t: mix54(t,4,5),'LR4+冷5')
print('\n交集优先：两榜交集全留，其余按 LR 概率补到 9')
def inter(t):
    A=set(LR(t)); Bs=set(B(t)); z=list(A&Bs)
    for i in np.argsort(-Pr[t]):
        if i not in z: z.append(int(i))
        if len(z)>=9: break
    return z[:9]
bench(lambda t: inter(t),'交集+概率补')
print('\n交集优先 + 冷50 补')
def inter2(t):
    A=set(LR(t)); Bs=set(B(t)); z=list(A&Bs)
    r=B(t)
    for i in r:
        if i not in z: z.append(i)
        if len(z)>=9: break
    return z[:9]
bench(lambda t: inter2(t),'交集+冷50补')

print('\n组合：margin<X 换冷50版，且连错2期再换冷10')
def combo(t,x=0.002):
    return COLD(t) if False else None
for x in (0.001,0.002,0.003):
    cur=[0]
    def sel(t,x=x):
        return None
    # 用带状态的跑法
    hits=0;n=0;nc=0;ret=0.0;mx=0;c=0;sc=0
    for t in range(100,N):
        if not POK[t]: continue
        if c>=2: z=COLD(t); sc+=1
        elif marg(t)<x: z=B(t)
        else: z=LR(t)
        codes=sorted(sum([CMc[t][ORDER[i]] for i in z],[]))
        hit=NUM[t] in set(codes); nc+=len(codes);n+=1
        if hit: hits+=1;ret+=46.0/len(codes)-1.0;c=0
        else: ret-=1.0;c+=1;mx=max(mx,c)
    print('%-30s 中%5.2f%% 均%4.1f码 每元%+6.2f%% 最长连错%d 补冷%d次'%('margin<%.3f + 连错2→冷10'%x,100*hits/n,nc/n,100*ret/n,mx,sc))
