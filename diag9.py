# -*- coding: utf-8 -*-
"""九肖连错归因：哪一期容易漏？哪些指标能预警？"""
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
def keep_lr(t,k=9): return set(np.argsort(-Pr[t])[:k].tolist())
def keep_b(t,k=9,w=50):
    r1=np.argsort(hot(w,t)); r2=np.argsort(-Pr[t])
    k1={int(z):i for i,z in enumerate(r1)}; k2={int(z):i for i,z in enumerate(r2)}
    return set(sorted(range(12),key=lambda z:k1[z]+k2[z])[:k])

rowsd=[]
for t in range(100,N):
    if not POK[t]: continue
    p=np.sort(Pr[t])[::-1]
    margin=p[8]-p[9]
    ent=-np.sum(np.clip(Pr[t],1e-12,1)*np.log2(np.clip(Pr[t],1e-12,1)))
    A=keep_lr(t); B=keep_b(t)
    agree=len(A&B)
    phit=float(Pr[t][list(A)].sum())
    # 冷50 与 热50 的相对位置
    h50=hot(50,t); cold=set(np.argsort(h50)[:9].tolist()); hotq=set(np.argsort(-h50)[:9].tolist())
    rowsd.append(dict(t=t,p=per[t],d=dates[t],sz=zods[t],sn=int(NUM[t]),
                      A=A,B=B,agree=agree,margin=margin,ent=ent,phit=phit,
                      hitA=bool(NUM[t] in set(sum([CMc[t][ORDER[i]] for i in A],[]))),
                      hitB=bool(NUM[t] in set(sum([CMc[t][ORDER[i]] for i in B],[]))),
                      coldlap=len(B&cold), hotlap=len(B&hotq)))
R=rowsd
def rate(bin_,key):
    sub=[r for r in R if bin_[0]<=r[key]<bin_[1]]
    if not sub: return
    print('  %-8s %5d 期  漏率 %6.2f%%'%(str(bin_),len(sub),100*sum(1 for r in sub if not r['hitA'])/len(sub)))
print('样本 %d 期  九肖(LR) 总漏率 %.2f%%'%(len(R),100*sum(1 for r in R if not r['hitA'])/len(R)))
print('\n① 模型自估命中概率 phit 分箱 → 实际漏率')
for a,b in [(0.70,0.74),(0.74,0.76),(0.76,0.78),(0.78,0.80),(0.80,0.82),(0.82,0.90)]:
    rate((a,b),'phit')
print('\n② 第9/第10 名概率差 margin 分箱')
for a,b in [(-0.02,0.0),(0.0,0.002),(0.002,0.005),(0.005,0.01),(0.01,0.02),(0.02,0.1)]:
    rate((a,b),'margin')
print('\n③ 概率熵 ent（越小越集中）')
for a,b in [(3.3,3.45),(3.45,3.5),(3.5,3.55),(3.55,3.6),(3.6,3.7)]:
    rate((a,b),'ent')
print('\n④ 两种九肖的重合数 agree')
for k in range(3,10):
    sub=[r for r in R if r['agree']==k]
    if sub: print('  agree=%d  %4d 期  漏率 %6.2f%%  冷50版漏率 %6.2f%%'%(k,len(sub),
        100*sum(1 for r in sub if not r['hitA'])/len(sub),100*sum(1 for r in sub if not r['hitB'])/len(sub)))
print('\n⑤ 连错状态（上期是否漏）')
for s in (0,1,2,3):
    sub=[r for r in R if r['prev_streak']==s] if False else None
# 用当前连错数标记
for r in R: r['s']=0
cur=0
for r in R:
    r['s']=cur
    cur = cur+1 if not r['hitA'] else 0
for s in (0,1,2,3,4):
    sub=[r for r in R if r['s']==s]
    if sub: print('  上期连错=%d  %4d 期  漏率 %6.2f%%'%(s,len(sub),100*sum(1 for r in sub if not r['hitA'])/len(sub)))
print('\n⑥ 月份')
mm=collections.defaultdict(lambda:[0,0])
for r in R:
    k=r['d'][5:7]; mm[k][0]+=1; mm[k][1]+= (0 if r['hitA'] else 1)
for k in sorted(mm):
    print('  %s月 %4d 期 漏率 %6.2f%%'%(k,mm[k][0],100*mm[k][1]/mm[k][0]))
print('\n⑦ 星期（开奖日）')
wd=collections.defaultdict(lambda:[0,0])
import datetime
for r in R:
    k=datetime.date.fromisoformat(r['d']).weekday(); wd[k][0]+=1; wd[k][1]+=(0 if r['hitA'] else 1)
for k in sorted(wd): print('  周%d %4d 期 漏率 %6.2f%%'%(k+1,wd[k][0],100*wd[k][1]/wd[k][0]))
print('\n⑧ 上期特肖与本期超热肖的关系：上期特肖是否在本期九肖里')
subA=[r for r in R if Z[r['t']-1] in r['A']]; subN=[r for r in R if Z[r['t']-1] not in r['A']]
print('  上期肖在本期九肖(含)：%d 期 漏率 %.2f%%'%(len(subA),100*sum(1 for r in subA if not r['hitA'])/len(subA)))
print('  上期肖不在本期九肖  ：%d 期 漏率 %.2f%%'%(len(subN),100*sum(1 for r in subN if not r['hitA'])/len(subN)))
json.dump([{k:(list(v) if isinstance(v,set) else v) for k,v in r.items()} for r in R],open('diag9.json','w'),ensure_ascii=False)
