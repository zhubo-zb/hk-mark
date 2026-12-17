import json,numpy as np,itertools
rows=json.load(open('/tmp/feat.json'))
groups={}
for r in rows: groups.setdefault((r['d'],r['p']),[]).append(r)
keys=sorted(groups,key=lambda k:(k[0],int(k[1])))
ks=[k for k in keys if any(x['hit']==1 for x in groups[k])]
P=[];dates=[]
for k in ks:
    g=groups[k]
    P.append(dict(sc=np.array([r['sc'] for r in g]),tail=np.array([r['tail'] for r in g],float),
      zod=np.array([r['zod'] for r in g],float),rk=np.array([r['rk'] for r in g],float),
      pool=np.array([r['pool'] for r in g],bool),act=[j for j,r in enumerate(g) if r['hit']==1][0]))
    dates.append(k[0])
segs=[[i for i,d in enumerate(dates) if d<c] for c in ('2024-01-01','2025-07-01')]+[[i for i,d in enumerate(dates) if d>='2025-07-01']]
CFG=[(0.4,0.6),(0.5,0.8),(0.6,1.0),(0.3,0.4),(0.7,1.2)]
def pick(p,cfg,k=24):
    ids=np.where(p['pool'])[0]
    ranks=np.zeros(len(p['sc']))
    for B,C in cfg:
        u=-p['sc']+B*p['tail']+C*p['zod']
        order=ids[np.argsort(-u[ids])]
        ranks[order]+=np.arange(len(ids))
    return set(ids[np.argsort(ranks[ids])[:k]])
def acc(idx,cfg):
    return sum(1 for i in idx if P[i]['act'] in pick(P[i],cfg))
print('全量',round(100*acc(range(len(P)),CFG)/len(P),2),'segs',[round(100*acc(x,CFG)/len(x),2) for x in segs])
for sub in ([CFG[1]],[CFG[0],CFG[1],CFG[2]],[CFG[0],CFG[1]],[CFG[1],CFG[2],CFG[3],CFG[4]]):
    print(sub, round(100*acc(range(len(P)),sub)/len(P),2))
