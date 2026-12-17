import json
from bisect import bisect_left
from collections import defaultdict
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    for j in range(lo,hi): rows.append(dict(d=ao[j]['date'],a=ao[j]['sp']))
N=len(rows); cut=int(N*.6); tr=rows[:cut]; va=rows[cut:]
# 枚举所有块 [s,e]，长度2-8
blocks=[]
for s in range(1,50):
    for L in range(2,9):
        e=s+L-1
        if e>49: break
        ntr=sum(1 for r in tr if s<=r['a']<=e)/len(tr)
        nva=sum(1 for r in va if s<=r['a']<=e)/len(va)
        blocks.append(dict(s=s,e=e,L=L,tr=ntr,va=nva,e_tr=ntr-L/47,e_va=nva-L/47))
# 只用训练段做贪心，验证段评估
def greedy(budget,need_val=False):
    cand=[b for b in blocks if b['e_tr']>0 and (b['e_va']>0 or not need_val)]
    cand.sort(key=lambda b:-b['e_tr']/b['L'])   # 每码 edge 密度
    used=[]; taken=set()
    for b in cand:
        rng=set(range(b['s'],b['e']+1))
        if rng & taken: continue
        if len(taken)+b['L']>budget: continue
        used.append(b); taken|=rng
        if len(taken)>=budget-2: break
    return used,sorted(taken)
for budget in (10,13,16,19):
    for nv in (False,True):
        used,cd=greedy(budget,nv)
        hit=sum(1 for r in rows if r['a'] in cd); n=len(rows)
        m=defaultdict(lambda:[0,0,0])
        for r in rows:
            k=r['d'][:7]; m[k][1]+=1; m[k][2]+=len(cd)
            if r['a'] in cd: m[k][0]+=1
        nets=[v[0]*47-v[2] for v in m.values()]
        ht=sum(1 for r in tr if r['a'] in cd); hv=sum(1 for r in va if r['a'] in cd)
        print('预算%d %s 实际%2d码 全样本%.2f%% 月净%+.0f 月错%.1f | 训练%+.2f 验证%+.2f'%(
            budget,'双段筛' if nv else '仅训练筛',len(cd),100.0*hit/n,sum(nets)/len(nets),
            sum(v[1]-v[0] for v in m.values())/len(m),
            (ht*47-len(cd)*len(tr))/len(tr),(hv*47-len(cd)*len(va))/len(va)))
        if budget==13 and nv:
            print('   选中块:',' '.join('%02d-%02d'%(b['s'],b['e']) for b in used))
            print('   码:',' '.join('%02d'%c for c in cd))
