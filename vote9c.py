# -*- coding: utf-8 -*-
"""仍 9 肖/36 码：连错后换榜（换一套 9 肖选法），看连错能不能断"""
import json
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
N=len(rows); ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
CMc=[codes_map(l) for l in lys]
Pr=np.load('pr_cache.npz')['Pr']
Z=np.array([ORDER.index(z) for z in zods]); NUM=np.array(nums)

def hot(w,t):
    s=np.zeros(12)
    for z in Z[max(0,t-w):t]: s[z]+=1
    return s
def norm(s):
    s=np.asarray(s,float); r=s.max()-s.min()
    return (s-s.mean())/(r if r>1e-9 else 1)
def rk(s):
    sc=np.asarray(s,float)+np.arange(12)*1e-9
    return list(np.argsort(-sc))

def A(t): return rk(Pr[t])[:9]                      # LR 九肖
def B(t):                                           # 冷50 名次 + LR 名次
    r1=np.argsort(hot(50,t)); r2=np.argsort(-Pr[t])
    k1={int(z):i for i,z in enumerate(r1)}; k2={int(z):i for i,z in enumerate(r2)}
    return sorted(range(12),key=lambda z:k1[z]+k2[z])[:9]
def RV(t): return rk(Pr[t])[::-1][:9]               # LR 反榜（最不看好的 9 肖）
def COLD(t): return list(np.argsort(hot(10,t)))[:9]

def ev(pick,tag):
    hits=0;n=0;nc=0;ret=0.0;mx=0;cur=0;recs=[]
    for t in range(100,N):
        z=pick[t]; codes=sorted(sum([CMc[t][ORDER[i]] for i in z],[]))
        hit=NUM[t] in set(codes); nc+=len(codes);n+=1
        if hit: hits+=1;ret+=46.0/len(codes)-1.0;cur=0
        else: ret-=1.0;cur+=1;mx=max(mx,cur)
        recs.append(dict(t=t,p=per[t],d=dates[t],z=z,codes=codes,sn=int(NUM[t]),sz=zods[t],hit=bool(hit)))
    print('%-30s 中%5.2f%% 均%4.1f码 每元%+6.2f%% 最长连错%d'%(tag,100*hits/n,nc/n,100*ret/n,mx))
    return dict(rate=hits/n,nc=nc/n,ret=ret/n,mx=mx,n=n,hits=hits,recs=recs)

print('基准')
r0=ev({t:A(t) for t in range(100,N)},'LR 九肖')
r1=ev({t:B(t) for t in range(100,N)},'冷50+LR 名次和')

# 换榜方案：连错到 2 期后，下一期改用 X
def switcher(base, alt, trig=2, revert=1, tag=''):
    pick={}; streak=0; sw=0
    for t in range(100,N):
        z = alt(t) if (streak>=trig) else base(t)
        if streak>=trig: sw+=1
        pick[t]=z
        codes=sorted(sum([CMc[t][ORDER[i]] for i in z],[]))
        if NUM[t] in set(codes): streak=0
        else: streak+=1
    r=ev(pick,tag); r['sw']=sw; return r

print('\n换榜（仍 9 肖 36 码）')
sw={}
sw['LR→冷50+LR']=switcher(A,B,2,0,'连错2期→冷50+LR榜')
sw['LR→LR反榜']=switcher(A,RV,2,0,'连错2期→LR反榜')
sw['LR→冷10']=switcher(A,COLD,2,0,'连错2期→冷10榜')
sw['冷50+LR→LR']=switcher(B,A,2,0,'冷50+LR→连错2期换LR')
sw['B→B反榜']=switcher(B,lambda t: rk(np.argsort(hot(50,t)) + 1e-9)[:9],2,0,'冷50名次和→反榜(热50)')
# 三名次和 + LR 混合
print('\n三名次和（冷30+冷50+LR）')
for w in (30,40,50,60):
    def F(t,w=w):
        r2=np.argsort(-Pr[t]); k2={int(z):i for i,z in enumerate(r2)}
        ks=[]
        for ww in (w-10,w,w+10):
            r1=np.argsort(hot(ww,t)); ks.append({int(z):i for i,z in enumerate(r1)})
        return sorted(range(12),key=lambda z:sum(k[z] for k in ks)+k2[z])[:9]
    ev({t:F(t) for t in range(100,N)},'冷%d±10+LR 名次和'%w)

json.dump({k:{kk:vv for kk,vv in v.items() if kk!='recs'} for k,v in {'LR':r0,'B':r1,**{'sw_'+k:v for k,v in sw.items()}}.items()},
          open('vote9c.json','w'),ensure_ascii=False)
