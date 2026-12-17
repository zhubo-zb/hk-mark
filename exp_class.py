# -*- coding: utf-8 -*-
"""相位对齐：生肖名每年轮换，但「号码 mod 12 类」不轮换。
按类统计历史冷热，再映射回当年生肖——看能否突破 78.6%"""
import json, collections
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
N=len(rows); CMc=[codes_map(l) for l in lys]; ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
Pr=np.load('pr_cache.npz')['Pr']; POK=np.load('pr_cache.npz')['ok']
Z=np.array([ORDER.index(z) for z in zods]); NUM=np.array(nums); LY=[int(x) for x in lys]
CL=np.array([(int(n)-1)%12 for n in nums])          # 号码 mod12 类
# 每年：生肖 -> 类
Z2C=[]; C2Z=[]
for y in LY:
    m=CMc[0]
    zc={};cz={}
    for i,zn in enumerate(ORDER):
        c=(CMc[0][zn][0]-1)%12
        zc[i]=c;cz[c]=i
    Z2C.append(zc);C2Z.append(cz)
ZCF=np.array([[Z2C[t][i] for i in range(12)] for t in range(N)])   # t,z->class
def cls_hot(w,t):
    s=np.zeros(12)
    for c in CL[max(0,t-w):t]: s[c]+=1
    return s
def c2z(t,s):
    """类的分数 -> 当年 12 肖分数"""
    o=np.zeros(12)
    for i in range(12): o[i]=s[ZCF[t][i]]
    return o
def ev(sel,tag,base=None):
    hits=0;n=0;nc=0;ret=0.0;mx=0;c=0
    for t in range(100,N):
        if base is not None and not base[t]: continue
        z=sel(t); codes=sorted(sum([CMc[t][ORDER[i]] for i in z],[]))
        h=NUM[t] in set(codes); nc+=len(codes);n+=1
        if h: hits+=1;ret+=46.0/len(codes)-1.0;c=0
        else: ret-=1.0;c+=1;mx=max(mx,c)
    print('%-32s 中%5.2f%% 均%4.2f码 每元%+6.2f%% 最长连错%d 保本%.2f%%'
          %(tag,100*hits/n,nc/n,100*ret/n,mx,100*nc/n/46))
    return dict(rate=hits/n,nc=nc/n,ret=ret/n,mx=mx,n=n,be=(nc/n)/46)
out={}
for w in (10,20,30,50,80,120,200,400):
    out['class%d'%w]=ev(lambda t,w=w:list(np.argsort(-c2z(t,cls_hot(w,t)))[:9]),'类冷热 w=%d 取冷 9'%w)
for w in (10,20,30,50,80,120,200):
    out['classhot%d'%w]=ev(lambda t,w=w:list(np.argsort(c2z(t,cls_hot(w,t)))[:9]),'类冷热 w=%d 取热 9'%w)
json.dump(out,open('exp_class.json','w'),ensure_ascii=False)
