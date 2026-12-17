import json,numpy as np
rows=json.load(open('/tmp/feat.json'))
groups={}
for r in rows: groups.setdefault((r['d'],r['p']),[]).append(r)
keys=sorted(groups,key=lambda k:(k[0],int(k[1])))
ks=[k for k in keys if any(x['hit']==1 for x in groups[k])]
P=[];dates=[]
for k in ks:
    g=groups[k]
    P.append((np.array([r['sc'] for r in g]),np.array([r['tail'] for r in g],float),
              np.array([r['zod'] for r in g],float),np.array([r['rk'] for r in g],float),
              np.array([r['pool'] for r in g],bool),
              [j for j,r in enumerate(g) if r['hit']==1][0]))
    dates.append(k[0])
def acc(idx,A,B,C,D=0,k=24):
    h=0
    for i in idx:
        sc,tail,zod,rk,pool,act=P[i]
        u=A*(-sc)+B*tail+C*zod+D*(-rk)
        ids=np.where(pool)[0]
        h+=int(act in ids[np.argsort(-u[ids])[:k]])
    return h
N=len(P); third=[i for i,d in enumerate(dates) if d<'2024-01-01'],[i for i,d in enumerate(dates) if '2024-01-01'<=d<'2025-07-01'],[i for i,d in enumerate(dates) if d>='2025-07-01']
rows_out=[]
for B in (0.4,0.5,0.6,0.7,0.8):
    for C in (0.4,0.6,0.8,1.0,1.2,1.5):
        r=[round(100*acc(seg,1,B,C)/len(seg),2) for seg in third]
        rows_out.append((round(100*acc(range(N),1,B,C)/N,2),B,C,r))
rows_out.sort(reverse=True)
for t in rows_out[:10]: print(t)
