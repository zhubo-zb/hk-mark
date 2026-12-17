# -*- coding: utf-8 -*-
"""定稿：三种数字模型对下一期 347 的生肖打分与最终单肖"""
import json, math
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

# 扩一格用于预测当期
NEXT_LY=2026
nums.append(nums[-1]); lys.append(NEXT_LY); zods.append(zods[-1])
per.append(per[-1]+1); dates.append('2026-12-13')
NX=len(nums)            # 预测目标下标 = NX-1
# 目标期号码表用当年（2026）
cm_next=codes_map(NEXT_LY)
CN=[sorted(cm_next[ORDER[i]]) for i in range(12)]
CW=[len(c) for c in CN]

# ---------- A. 12 肖特征模型 ----------
dec=np.zeros(12); trans=np.zeros((12,12)); lastseen=[-1]*12
for t in range(1,N):
    z=IX[zods[t]]; trans[IX[zods[t-1]]][z]+=1
    dec=dec*math.exp(-1/12.0); dec[z]+=1; lastseen[z]=t
Fnext=feat(N,dec,trans,lastseen,cm=cm_next)
Xs=X; ys=y
scores={}
for k,mk in [('LR',make_pipeline(StandardScaler(),LogisticRegression(max_iter=3000,C=0.5))),
             ('GBDT',GradientBoostingClassifier(n_estimators=160,max_depth=3,learning_rate=0.05,
                    subsample=0.8,random_state=7))]:
    mk.fit(Xs,ys); scores[k]=mk.predict_proba(Fnext)[:,1]
print('A. 12 肖特征模型（全部数据重训）')
for k in scores:
    o=np.argsort(-scores[k])[:4]
    print('  %-5s '%k+' '.join('%s %.1f%%'%(ORDER[i],100*scores[k][i]) for i in o))

# ---------- B. 49 号码空间模型 ----------
NF=12
pref49=np.zeros((50,N+1))
for t in range(N):
    pref49[:,t+1]=pref49[:,t]; pref49[nums[t]][t+1]+=1
def feats(t,d49,dz,tc,c0,pa,si):
    ln=nums[t-1]; F=np.zeros((49,NF))
    for n in range(1,50):
        gap=min(t-1-last49[n],120) if last49[n]>=0 else 120
        F[n-1]=[gap,pref49[n][t]-pref49[n][max(0,t-20)],pref49[n][t]-pref49[n][max(0,t-60)],
                pref49[n][t]-pref49[n][max(0,t-150)],d49[n],1.0/(1.0+abs(n-ln)),
                tc[n%10],c0[n%3],pa[n%2],si[1 if n>24 else 0],dz[IX[zod(n,lys[t])]],n/49.0]
    return F
last49=[-999]*50; d49=np.zeros(50); dz=np.zeros(12)
tc=np.zeros(10); c0=np.zeros(3); pa=np.zeros(2); si=np.zeros(2)
for t in range(1,30):
    n=nums[t]
    d49*=math.exp(-1/15); d49[n]+=1; dz*=math.exp(-1/12); dz[IX[zods[t]]]+=1
    tc*=math.exp(-1/30); tc[n%10]+=1; c0*=math.exp(-1/30); c0[n%3]+=1
    pa*=math.exp(-1/30); pa[n%2]+=1; si*=math.exp(-1/30); si[1 if n>24 else 0]+=1
    last49[n]=t
Xl=[]; yl=[]; Tl=[]
for t in range(30,N):
    F=feats(t,d49,dz,tc,c0,pa,si)
    for i in range(49): Xl.append(F[i]); yl.append(1 if i+1==nums[t] else 0); Tl.append(t)
    n=nums[t]
    d49*=math.exp(-1/15); d49[n]+=1; dz*=math.exp(-1/12); dz[IX[zods[t]]]+=1
    tc*=math.exp(-1/30); tc[n%10]+=1; c0*=math.exp(-1/30); c0[n%3]+=1
    pa*=math.exp(-1/30); pa[n%2]+=1; si*=math.exp(-1/30); si[1 if n>24 else 0]+=1
    last49[n]=t
X49=np.array(Xl); y49=np.array(yl)
Fnext49=feats(N,d49,dz,tc,c0,pa,si)
m49=make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,C=0.3))
m49.fit(X49,y49)
p49=m49.predict_proba(Fnext49)[:,1]
topn=int(np.argmax(p49))+1
zs=np.zeros(12)
for n_ in range(1,50): zs[IX[zod(n_,NEXT_LY)]]+=p49[n_-1]
print('\nB. 49 号码空间模型')
print('  单号第一: %02d（%s）  前五号: %s'%(topn,zod(topn,NEXT_LY),
      ' '.join('%02d %.2f%%'%(int(i)+1,100*p49[i]) for i in np.argsort(-p49)[:5])))
print('  生肖汇总前四: '+' '.join('%s %.2f%%'%(ORDER[i],100*zs[i]) for i in np.argsort(-zs)[:4]))

# ---------- C. 合成 ----------
ens=scores['LR']/scores['LR'].sum()+scores['GBDT']/scores['GBDT'].sum()+zs/zs.sum()
ens/=ens.sum()
o=np.argsort(-ens)
print('\nC. 三模型等权合成')
for i in o: print('  %s %d码 %s → %.2f%%'%(ORDER[i],CW[i],' '.join('%02d'%x for x in CN[i]),100*ens[i]))
print('\n最终单肖 = %s（%d 码：%s）'%(ORDER[o[0]],CW[o[0]],' '.join('%02d'%x for x in CN[o[0]])))

json.dump({'target':{'date':'2026-12-13','period':347},
           'last':{'period':346,'date':'2026-12-12','num':18,'zod':'牛'},
           'order':ORDER,'codes':{ORDER[i]:CN[i] for i in range(12)},
           'scores':{k:[float(x) for x in v] for k,v in scores.items()},
           'zsum49':[float(x) for x in zs],'p49':[float(x) for x in p49],'topn':topn,
           'ens':[float(x) for x in ens]},open('num_final.json','w'),ensure_ascii=False)
print('已写 num_final.json')
