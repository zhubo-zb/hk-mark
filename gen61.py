import json
from bisect import bisect_left
from collections import defaultdict
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    for j in range(lo,hi): rows.append(dict(d=ao[j]['date'],a=ao[j]['sp'],pos=min(j-lo+1,6)))
N=len(rows); cut=int(N*.6); tr=rows[:cut]; va=rows[cut:]
# 每个位置：自由枚举 2-8 码块，按训练 edge 密度贪心拼预算
def pick_blocks(pos,budget):
    rr=[r for r in tr if r['pos']==pos]; nn=len(rr)
    if nn<20: return None
    cand=[]
    for s in range(1,50):
        for L in range(2,9):
            e=s+L-1
            if e>49: break
            p=sum(1 for r in rr if s<=r['a']<=e)/nn
            cand.append(dict(s=s,e=e,L=L,e_tr=p-L/47))
    cand=[b for b in cand if b['e_tr']>0]
    cand.sort(key=lambda b:-b['e_tr']/b['L'])
    used=[];taken=set()
    for b in cand:
        rng=set(range(b['s'],b['e']+1))
        if rng&taken: continue
        if len(taken)+b['L']>budget: continue
        used.append(b);taken|=rng
        if len(taken)>=budget-1: break
    return sorted(taken),used
for budget in (13,15,17,19):
    per={}
    for p in range(1,7):
        r=pick_blocks(p,budget)
        per[p]=r[0] if r else None
    seq=[]
    for r in rows:
        cd=per[r['pos']] or []
        seq.append((r['a'] in cd,len(cd),r))
    n=len(seq);h=sum(1 for s in seq if s[0]);cost=sum(s[1] for s in seq)
    m=defaultdict(lambda:[0,0,0])
    for s in seq:
        k=s[2]['d'][:7]; m[k][1]+=1; m[k][2]+=s[1]
        if s[0]: m[k][0]+=1
    nets=[v[0]*47-v[2] for v in m.values()]
    t=seq[:cut];v=seq[cut:]
    def ev(ss):
        hh=sum(1 for s in ss if s[0]);cc=sum(s[1] for s in ss);return (hh*47-cc)/len(ss)
    print('预算%d 码%.1f 命中%.2f%% 月净%+.0f 净%+d 月错%.1f | 训练%+.2f 验证%+.2f'%(
        budget,cost/n,100.0*h/n,sum(nets)/len(nets),h*47-cost,
        sum(v[1]-v[0] for v in m.values())/len(m),ev(t),ev(v)))
    if budget==13:
        for p in range(1,7):
            if per[p]: print('  pos%d 码: %s'%(p,' '.join('%02d'%c for c in per[p])))
        for p in range(1,7):
            r=pick_blocks(p,13)
            if r: print('  pos%d 块: %s'%(p,' '.join('%02d-%02d'%(b['s'],b['e']) for b in r[1])))
