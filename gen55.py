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
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]['sp']
    for j in range(lo,hi):
        r=ao[j]; rows.append(dict(d=r['date'],a=r['sp'],gh=h//10,gw=h%10,pos=min(j-lo+1,6)))
N=len(rows); cut=int(N*.6); tr=rows[:cut]
CELLN=Counter((r['gh'],r['pos']) for r in tr)
P={}
for p in range(1,7):
    rr=[r for r in tr if r['pos']==p]; n=len(rr)
    sc={i:sum(1 for r in rr if SEG[i][0]<=r['a']<=SEG[i][1])/n - SZ[i]/47 for i in range(10)}
    P[p]=sorted(sc,key=lambda i:-sc[i])
def cd(sel): return sum([list(range(SEG[i][0],SEG[i][1]+1)) for i in sel],[])
def sim(K):
    seq=[]
    for r in rows:
        if r['pos']<=3 and r['gh']>=3 and r['gw']<=4:
            c=set(range(1,10))|set(range(40,50))
        else:
            pool=list(P[r['pos']][:K])
            top=max(range(10),key=lambda i:R[r['gh']][i])
            if top not in pool and CELLN[(r['gh'],r['pos'])]>=20:
                # 替换池内该港头最弱段
                weak=min(pool,key=lambda i:R[r['gh']][i]); pool=[top if i==weak else i for i in pool]
            c=set(cd(pool))
        seq.append((r['a'] in c,len(c),r))
    n=len(seq); h=sum(1 for s in seq if s[0]); cost=sum(s[1] for s in seq)
    m=defaultdict(lambda:[0,0,0])
    for s in seq:
        k=s[2]['d'][:7]; m[k][1]+=1; m[k][2]+=s[1]
        if s[0]: m[k][0]+=1
    errs=[v[1]-v[0] for v in m.values()]; nets=[v[0]*47-v[2] for v in m.values()]
    mx=0;cur=0
    for s in seq:
        if not s[0]: cur+=1; mx=max(mx,cur)
        else: cur=0
    t_=seq[:cut]; v_=seq[cut:]
    ht=sum(1 for s in t_ if s[0]); hv=sum(1 for s in v_ if s[0]); ct=sum(s[1] for s in t_); cv=sum(s[1] for s in v_)
    print('%d段+港头修正 %2d码 命中%.2f%% 保本%.1f%% 月错%.1f 月净%+.0f 净%+d 赚月%d/%d 连错%2d | 训练%+.2f 验证%+.2f'%(
        K,round(cost/n),100.0*h/n,100.0*cost/n/47,sum(errs)/len(errs),sum(nets)/len(nets),h*47-cost,
        sum(1 for x in nets if x>0),len(nets),mx,(ht*47-ct)/len(t_),(hv*47-cv)/len(v_)))
for K in (4,5,6,7):
    sim(K)
