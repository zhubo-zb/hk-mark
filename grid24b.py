import json,numpy as np
rows=json.load(open('/tmp/feat.json'))
groups={}
for r in rows: groups.setdefault((r['d'],r['p']),[]).append(r)
keys=sorted(groups,key=lambda k:(k[0],int(k[1])))
ks=[k for k in keys if any(x['hit']==1 for x in groups[k])]
P=[];dates=[]
for k in ks:
    g=groups[k]
    sc=np.array([r['sc'] for r in g]); tail=np.array([r['tail'] for r in g],float)
    zod=np.array([r['zod'] for r in g],float); rk=np.array([r['rk'] for r in g],float)
    pool=np.array([r['pool'] for r in g],bool)
    act=[j for j,r in enumerate(g) if r['hit']==1][0]
    P.append((sc,tail,zod,rk,pool,act)); dates.append(k[0])
def acc(idx,A,B,C,D,k=24):
    h=0
    for i in idx:
        sc,tail,zod,rk,pool,act=P[i]
        u=A*(-sc)+B*tail+C*zod+D*(-rk)
        ids=np.where(pool)[0]
        h+=int(act in ids[np.argsort(-u[ids])[:k]])
    return h
tr=[i for i,d in enumerate(dates) if d<'2025-01-01']; te=[i for i,d in enumerate(dates) if d>='2025-01-01']
print('tr',len(tr),'te',len(te))
print('复现流水线(A1 B.6 C.25 D0):', round(100*acc(range(len(P)),1,0.6,0.25,0)/len(P),2), round(100*acc(te,1,0.6,0.25,0)/len(te),2))
best=None
for B in (0,0.3,0.6,1.0,1.5,2.0,3.0):
    for C in (-0.5,0,0.25,0.6,1.0):
        h=acc(tr,1,B,C,0)
        if best is None or h>best[0]: best=(h,B,C)
print('train best',best, round(100*best[0]/len(tr),2))
print('test', round(100*acc(te,1,best[1],best[2],0)/len(te),2), 'full', round(100*acc(range(len(P)),1,best[1],best[2],0)/len(P),2))
