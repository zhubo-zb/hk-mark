import json
from bisect import bisect_left
from collections import defaultdict
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
SEG=[(1,5),(6,9),(10,14),(15,19),(20,24),(25,29),(30,34),(35,39),(40,44),(45,49)]
SZ=[5,4,5,5,5,5,5,5,5,5]
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    for j in range(lo,hi):
        r=ao[j]; rows.append(dict(d=r['date'],a=r['sp'],pos=min(j-lo+1,6)))
N=len(rows); cut=int(N*.6); tr=rows[:cut]
P={}
for p in range(1,7):
    rr=[r for r in tr if r['pos']==p]; n=len(rr)
    sc={i:sum(1 for r in rr if SEG[i][0]<=r['a']<=SEG[i][1])/n - SZ[i]/47 for i in range(10)}
    P[p]=sorted(sc,key=lambda i:-sc[i])
def cd(sel): return sum([list(range(SEG[i][0],SEG[i][1]+1)) for i in sel],[])
for K in (4,5,6,7,8):
    seq=[]
    for r in rows:
        sel=P[r['pos']][:K]; c=set(cd(sel))
        seq.append((r['a'] in c,len(c),r))
    n=len(seq); h=sum(1 for s in seq if s[0]); cost=sum(s[1] for s in seq)
    m=defaultdict(lambda:[0,0,0])
    for s in seq:
        k=s[2]['d'][:7]; m[k][1]+=1; m[k][2]+=s[1]
        if s[0]: m[k][0]+=1
    errs=[v[1]-v[0] for v in m.values()]; nets=[v[0]*47-v[2] for v in m.values()]
    print('%d段 %d码  命中%.2f%% 保本%.1f%% 月错%.1f 月净%+.0f 净合计%+d 赚月%d/%d'%(
        K,round(cost/n),100.0*h/n,100.0*cost/n/47,sum(errs)/len(errs),sum(nets)/len(nets),h*47-cost,
        sum(1 for x in nets if x>0),len(nets)))
