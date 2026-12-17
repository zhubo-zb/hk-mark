import json,numpy as np,itertools
rows=json.load(open('/tmp/feat.json'))
groups={}
for r in rows: groups.setdefault((r['d'],r['p']),[]).append(r)
keys=sorted(groups,key=lambda k:(k[0],int(k[1])))
ks=[k for k in keys if any(x['hit']==1 for x in groups[k])]
P={p:[] for p in range(1,7)}
for k in ks:
    g=groups[k]; pos=g[0]['pos']
    P[pos].append((np.array([r['sc'] for r in g]),np.array([r['tail'] for r in g],float),
                   np.array([r['zod'] for r in g],float),np.array([r['pool'] for r in g],bool),
                   [j for j,r in enumerate(g) if r['hit']==1][0],k[0]))
def hit(items,B,C,k=24):
    h=0
    for sc,tail,zod,pool,act,d in items:
        u=-sc+B*tail+C*zod
        ids=np.where(pool)[0]
        h+=int(act in ids[np.argsort(-u[ids])[:k]])
    return h
for pos in range(1,7):
    it=P[pos]; n=len(it)
    if not n: continue
    segs=[('20-23',[x for x in it if x[5]<'2024-01-01']),('24-25H1',[x for x in it if '2024-01-01'<=x[5]<'2025-07-01']),('25H2-',[x for x in it if x[5]>='2025-07-01'])]
    base=(hit(it,0.5,0.8), [round(100*hit(s,0.5,0.8)/max(len(s),1),1) for _,s in segs])
    best=[]
    for B in (0.2,0.5,0.8,1.2):
        for C in (0.4,0.8,1.2,1.6,2.0):
            best.append((hit(it,B,C),B,C))
    best.sort(reverse=True)
    print('pos%d n=%d 现役 %d %.1f%% 分 %s | 最优 %s 分 %s'%(pos,n,base[0],100*base[0]/n,base[1],best[0][:3],
          [round(100*hit(s,best[0][1],best[0][2])/max(len(s),1),1) for _,s in segs]))
