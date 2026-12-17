import json
from bisect import bisect_left
from collections import defaultdict,Counter
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
SEG=[(1,5),(6,9),(10,14),(15,19),(20,24),(25,29),(30,34),(35,39),(40,44),(45,49)]
SZ=[5,4,5,5,5,5,5,5,5,5]
PJ={1:[0,2,3,9],2:[0,1,7,9],3:[0,4,5,7],4:[1,2,3,8],5:[2,3,4,9],6:[0,4,6,7]}
R={0:[12.4,7.6,9.3,12.8,11.7,7.2,8.6,11.4,9.0,10.0],1:[11.8,10.0,10.0,10.7,10.9,9.7,10.9,10.4,6.2,9.5],
   2:[10.2,9.1,9.9,8.8,10.6,9.1,10.9,12.0,6.9,12.4],3:[9.5,11.4,10.0,7.3,6.8,9.5,9.1,11.8,11.8,12.7],
   4:[13.3,11.4,9.2,8.1,7.4,8.1,9.6,10.7,10.3,11.8]}
POSPOOL={1:[1,9,7,6],2:[0,1,7,9],3:[0,4,1,5],4:[3,2,0,6],5:[2,8,9,3],6:[7,4,0,6]}
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]['sp']
    for j in range(lo,hi):
        rows.append(dict(d=ao[j]['date'],a=ao[j]['sp'],gh=h//10,gw=h%10,pos=min(j-lo+1,6)))
N=len(rows); cut=int(N*.6); tr=rows[:cut]; va=rows[cut:]
CELLN=Counter((r['gh'],r['pos']) for r in tr)
def cd(sel): return sum([list(range(SEG[i][0],SEG[i][1]+1)) for i in sel],[])
def base_pool(r):
    if r['pos']<=3 and r['gh']>=3 and r['gw']<=4: return set(range(1,10))|set(range(40,50))
    if r['pos']>=5: return set(cd(POSPOOL[r['pos']]))
    if CELLN[(r['gh'],r['pos'])]>=20:
        b=list(PJ[r['pos']]); low=min(b,key=lambda i:R[r['gh']][i]); t=max(range(10),key=lambda i:R[r['gh']][i])
        return set(cd(b if t in b else [t if i==low else i for i in b]))
    return set(cd(POSPOOL[r['pos']]))
# 码×位置 训练命中率
CR={}
for p in range(1,7):
    np_=sum(1 for r in tr if r['pos']==p)
    CR[p]={c:sum(1 for r in tr if r['pos']==p and r['a']==c)/max(np_,1) for c in range(1,50)}
tiers=[('保14',14),('保13',13),('保12',12),('保11',11),('保10',10),('保9',9),('保8',8)]
for nm,K in tiers:
    seq=[];m=defaultdict(lambda:[0,0,0])
    for r in rows:
        pool=base_pool(r)
        if K: pool=set(sorted(pool,key=lambda c:-CR[r['pos']][c])[:K])
        hit=r['a'] in pool
        seq.append((hit,len(pool),r))
        k=r['d'][:7]; m[k][1]+=1; m[k][2]+=len(pool)
        if hit: m[k][0]+=1
    n=len(seq); h=sum(1 for s in seq if s[0]); cost=sum(s[1] for s in seq)
    nets=[v[0]*47-v[2] for v in m.values()]; errs=[v[1]-v[0] for v in m.values()]
    mx=0;cur=0
    for s in seq:
        if not s[0]: cur+=1; mx=max(mx,cur)
        else: cur=0
    t1=seq[:cut];t2=seq[cut:]
    def ev(ss): 
        hh=sum(1 for s in ss if s[0]); cc=sum(s[1] for s in ss); return (hh*47-cc)/len(ss)
    print('%-6s 码%.2f 命中%.2f%% 保本%.1f%% 月错%.1f 月净%+.0f 连错%2d | 训练%+.2f 验证%+.2f'%(
        nm,cost/n,100.0*h/n,100.0*cost/n/47,sum(errs)/len(errs),sum(nets)/len(nets),mx,ev(t1),ev(t2)))
