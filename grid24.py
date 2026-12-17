import json,numpy as np,itertools
rows=json.load(open('/tmp/feat.json'))
groups={}
for r in rows: groups.setdefault((r['d'],r['p']),[]).append(r)
keys=sorted(groups,key=lambda k:(k[0],int(k[1])))
G=[[g for g in groups[k]] for k in keys if any(x['hit']==1 for x in groups[k])]
def arrays(g):
    rk=np.array([r['rk'] for r in g],float); tail=np.array([r['tail'] for r in g],float)
    zod=np.array([r['zod'] for r in g],float); pool=np.array([r['pool'] for r in g],bool)
    act=[j for j,r in enumerate(g) if r['hit']==1][0]
    return rk,tail,zod,pool,act
P=[arrays(g) for g in G]
dates=[k[0] for k in keys if any(x['hit']==1 for x in groups[k])]
def acc(idx,ws,k=24):
    hits=0
    for i in idx:
        rk,tail,zod,pool,act=P[i]
        s=ws[0]*(-rk)+ws[1]*tail+ws[2]*zod
        ids=np.where(pool)[0]
        top=ids[np.argsort(-s[ids])[:k]]
        hits+=int(act in top)
    return hits
tr=[i for i,d in enumerate(dates) if d<'2025-01-01']
te=[i for i,d in enumerate(dates) if d>='2025-01-01']
print('train',len(tr),'test',len(te))
best=None
for a in (0,0.2,0.5,1.0,2.0,4.0):
    for b in (-1.0,-0.4,0,0.4,0.8,1.6):
        for c in (-0.6,-0.2,0,0.2,0.6):
            h=acc(tr,(a,b,c)); 
            if best is None or h>best[0]: best=(h,a,b,c)
print('best train',best,'rate',round(100*best[0]/len(tr),2))
w=best[1:]
print('test rate',round(100*acc(te,w)/len(te),2),'full',round(100*acc(range(len(P)),w)/len(P),2))
# 基准: 纯 rk 排序
print('baseline rk full',round(100*acc(range(len(P)),(1,0,0))/len(P),2),'test',round(100*acc(te,(1,0,0))/len(te),2))
