# -*- coding: utf-8 -*-
"""数字模型法：12 项数值特征给每个生肖打分，逐期只押 1 肖。严格样本外检验 + 当期推荐。"""
import json, math
import numpy as np

ORDER = ['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
IX = {z:i for i,z in enumerate(ORDER)}
BM = {2019:'猪',2020:'鼠',2021:'牛',2022:'虎',2023:'兔',2024:'龙',2025:'蛇',2026:'马'}
CNY = {2019:'2019-02-05',2020:'2020-01-25',2021:'2021-02-12',2022:'2022-02-01',
       2023:'2023-01-22',2024:'2024-02-10',2025:'2025-01-29',2026:'2026-02-17'}

def zy(d):
    y = int(d[:4])
    return y-1 if d < CNY[y] else y

def codes_map(ly):
    base = IX[BM[ly]]
    m = {z:[] for z in ORDER}
    for n in range(1,50):
        m[ORDER[(base-(n-1)) % 12]].append(n)
    return m

def zod(n, ly):
    return ORDER[(IX[BM[ly]]-(n-1)) % 12]

# ---------------- 数据 ----------------
D = json.load(open('ao_all.json'))
rows = [(r['lotteryDate'][:10], int(r['period']), int(r['numberList'][6]['number']),
         r['numberList'][6].get('shengXiao')) for r in D]
rows.sort(key=lambda x:(x[0],x[1]))

NEW = [('2026-11-30',334,24),('2026-12-01',335,22),('2026-12-02',336,2),('2026-12-03',337,2),
       ('2026-12-04',338,42),('2026-12-05',339,14),('2026-12-06',340,27),('2026-12-07',341,4),
       ('2026-12-08',342,12),('2026-12-09',343,1),('2026-12-10',344,13),('2026-12-11',345,46),
       ('2026-12-12',346,18)]
for d,p,n in NEW:
    if (d,p) > (rows[-1][0], rows[-1][1]):
        rows.append((d,p,n,None))
rows.sort(key=lambda x:(x[0],x[1]))

dates=[r[0] for r in rows]; per=[r[1] for r in rows]; nums=[r[2] for r in rows]
lys=[zy(d) for d in dates]; zods=[zod(n,l) for n,l in zip(nums,lys)]
mism=sum(1 for r,z in zip(rows,zods) if r[3] and r[3]!=z)

N=len(rows)
P=np.zeros((N,12)); NC=np.zeros((N,12)); CM=[codes_map(l) for l in lys]
for t in range(N):
    for i,z in enumerate(ORDER):
        NC[t,i]=len(CM[t][z]); P[t,i]=NC[t,i]/49.0
print('期数 %d | %s %d → %s %d 特%d %s' % (N, dates[0], per[0], dates[-1], per[-1], nums[-1], zods[-1]))
print('与源生肖字段不一致 %d 条' % mism)
print('理论单肖期望命中 %.2f%%' % (100*np.mean((P**2).sum(1))))
print('末 13 期特肖:', ''.join(zods[-13:]))

pref=np.zeros((12,N+1))
for t in range(N):
    for i in range(12): pref[i][t+1]=pref[i][t]
    pref[IX[zods[t]]][t+1]+=1

W=12
def feat(t, dec, trans, lastseen, cm=None):
    F=np.zeros((12,W))
    ln=nums[t-1]; ln2=nums[t-2] if t>=2 else nums[t-1]
    w7=nums[max(0,t-7):t]
    cm=CM[t] if cm is None else cm; pz=IX[zods[t-1]]; rsum=trans[pz].sum()
    for i,z in enumerate(ORDER):
        c=cm[z]
        c10=pref[i][t]-pref[i][max(0,t-10)]
        c30=pref[i][t]-pref[i][max(0,t-30)]
        c80=pref[i][t]-pref[i][max(0,t-80)]
        gap=min(t-1-lastseen[i],80) if lastseen[i]>=0 else 80
        mk=(trans[pz][i]+0.5)/(rsum+6.0)
        near1=1.0/(1.0+min(abs(ln-x) for x in c))
        near2=1.0/(1.0+min(abs(ln2-x) for x in c))
        tail=1.0 if any(x%10==ln%10 for x in c) else 0.0
        r012=sum(1 for x in c if (ln%3)==(x%3))/len(c)
        par=sum(1 for x in c if (x%2)==(ln%2))/len(c)
        siz=sum(1 for x in c if (x>24)==(ln>24))/len(c)
        F[i]=[c10,c30,c80,gap,mk,dec[i],near1,near2,tail,r012,par,siz]
    return F

dec=np.zeros(12); trans=np.zeros((12,12)); lastseen=[-1]*12
for t in range(1,30):
    z=IX[zods[t]]; trans[IX[zods[t-1]]][z]+=1
    dec=dec*math.exp(-1/12.0); dec[z]+=1; lastseen[z]=t

Xs=[]; ys=[]; Ts=[]
for t in range(30,N):
    F=feat(t,dec,trans,lastseen); truth=IX[zods[t]]
    for i in range(12):
        Xs.append(F[i]); ys.append(1 if i==truth else 0); Ts.append(t)
    z=truth; trans[IX[zods[t-1]]][z]+=1
    dec=dec*math.exp(-1/12.0); dec[z]+=1; lastseen[z]=t

X=np.array(Xs); y=np.array(ys); T=np.array(Ts)
print('候选样本', X.shape[0], '期', T.min(), '-', T.max())

# ---------------- 切分 ----------------
periods=sorted(set(T.tolist()))
cut=periods[int(len(periods)*0.6)]
tr=T<cut; te=T>=cut
print('训练期 %d-%d (%d 期) | 测试期 %d-%d (%d 期)' %
      (T[tr].min(),T[tr].max(),len(set(T[tr].tolist())),T[te].min(),T[te].max(),len(set(T[te].tolist()))))

def acc_topk(model, mask, k=1):
    tt=T[mask]; pr=model.predict_proba(X[mask])[:,1]
    hits=0; hit3=0; n=0
    for t in sorted(set(tt.tolist())):
        idx=np.where(tt==t)[0]
        res=pr[idx]; cand=idx[np.argsort(-res)]
        truth=IX[zods[t]]
        order=[np.where(idx==c)[0][0] for c in cand]
        top=[ int(np.where(X[mask][c][:0]==0)) for c in []]
        # 恢复候选对应的生肖下标
        base=(t-30)*12
        ztop=[ (c+ (base))%12 for c in []]
        hits+=0; n+=1
    return hits,n

# 简单可靠：按 t 切块，直接用下标映射
def eval_model(model, mask, name, k=1):
    tt=T[mask]; Xm=X[mask]
    pr=model.predict_proba(Xm)[:,1]
    n=hits1=hits3=0; rowsn=[]
    for t in sorted(set(tt.tolist())):
        idx=np.where(tt==t)[0]
        # 每个 t 的候选行按生肖序 0..11 排列
        res=pr[idx]
        truth=IX[zods[t]]
        o=np.argsort(-res)
        n+=1
        if o[0]==truth: hits1+=1
        if truth in o[:3]: hits3+=1
        rowsn.append((t,int(o[0])))
    exp=float(np.mean([(P[t]**2).sum() for t in sorted(set(tt.tolist()))]))
    return {'name':name,'n':n,'top1':hits1/n,'top3':hits3/n,'exp':exp,
            'z':(hits1/n-exp)*math.sqrt(n)/math.sqrt(exp*(1-exp)) if exp<1 else 0,
            'picks':rowsn}

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

models={
 'LR': make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, C=0.5)),
 'GBDT': GradientBoostingClassifier(n_estimators=160, max_depth=3, learning_rate=0.05,
                                    subsample=0.8, random_state=7),
 'RF': RandomForestClassifier(n_estimators=300, max_depth=6, min_samples_leaf=40,
                              random_state=7, n_jobs=-1),
}
outs={}
for k,m in models.items():
    m.fit(X[tr],y[tr])
    outs[k]=eval_model(m,te,k)

# 基线
def hist_picks(mask, rule):
    tt=T[mask]; picks=[]
    for t in sorted(set(tt.tolist())):
        cnt=[(pref[i][t]-pref[i][max(0,t-w)]) for i in range(12)]
        picks.append((t, int(np.argmin(cnt)) if rule=='cold' else int(np.argmax(cnt))))
    return picks
for name,rule,w in [('近10期最冷','cold',10),('近10期最热','hot',10),('近30期最冷','cold',30)]:
    tt=T[te]; base=None
    picks=[]
    for t in sorted(set(tt.tolist())):
        cnt=[(pref[i][t]-pref[i][max(0,t-w)]) for i in range(12)]
        picks.append((t,int(np.argmin(cnt)) if rule=='cold' else int(np.argmax(cnt))))
    hits=sum(1 for t,p in picks if p==IX[zods[t]])/len(picks)
    outs[name]={'name':name,'n':len(picks),'top1':hits,'top3':None,'exp':outs['LR']['exp']}

for k,v in outs.items():
    print('%-10s n=%d top1=%.2f%% 期望=%.2f%% 超额=%+.2f point %s' %
          (k, v['n'], 100*v['top1'], 100*v['exp'], 100*(v['top1']-v['exp']),
           ('top3=%.2f%%'%(100*v['top3'])) if v['top3'] is not None else ''))

json.dump({'order':ORDER,'dates':dates,'per':per,'nums':nums,'zods':zods,'lys':lys,
           'metrics':{k:{kk:(vv if kk!='picks' else None) for kk,vv in v.items()} for k,v in outs.items()}},
          open('num_result.json','w'), ensure_ascii=False)
print('已写 num_result.json')
