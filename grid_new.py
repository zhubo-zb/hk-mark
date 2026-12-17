import json,numpy as np
rows=json.load(open('/tmp/feat2.json'))
groups={}
for r in rows: groups.setdefault((r['d'],r['p']),[]).append(r)
keys=sorted(groups,key=lambda k:(k[0],int(k[1])))
ks=[k for k in keys if any(x['hit']==1 for x in groups[k])]
P=[];dates=[]
for k in ks:
    g=groups[k]
    P.append(dict(sc=np.array([r['sc'] for r in g]),tail=np.array([r['tail'] for r in g],float),
      zod=np.array([r['zod'] for r in g],float),tq=np.array([r['tq'] for r in g],float),
      qv=np.array([r['qv'] for r in g],float),d0=np.array([r['d0'] for r in g],float),
      dh=np.array([r['dh'] for r in g],float),last=np.array([r['last'] for r in g],float),
      pool=np.array([r['pool'] for r in g],bool),act=[j for j,r in enumerate(g) if r['hit']==1][0]))
    dates.append(k[0])
def acc(idx,w,k=24):
    h=0
    for i in idx:
        p=P[i]; u=-(p['sc'])+w.get('B',0.5)*p['tail']+w.get('C',0.8)*p['zod']+w.get('D',0)*(-p['tq'])+w.get('E',0)*p['qv']+w.get('F',0)*(p['d0']<=1)+w.get('G',0)*(p['last']==1)+w.get('H',0)*(p['dh']<=1)
        ids=np.where(p['pool'])[0]
        h+=int(p['act'] in ids[np.argsort(-u[ids])[:k]])
    return h
segs=[[i for i,d in enumerate(dates) if d<c] for c in ('2024-01-01','2025-07-01')]+[[i for i,d in enumerate(dates) if d>='2025-07-01']]
def rep(name,w):
    full=acc(range(len(P)),w)
    s=[round(100*acc(x,w)/len(x),2) for x in segs]
    print('%-18s full %.2f%%  segs %s'%(name,100*full/len(P),s))
rep('基线 B.5 C.8',{'B':0.5,'C':0.8})
for D in (0.2,0.4,0.8): rep('D(tq)=%.1f'%D,{'B':0.5,'C':0.8,'D':D})
for E in (-0.2,-0.4,0.2): rep('E(qv)=%.1f'%E,{'B':0.5,'C':0.8,'E':E})
for F in (-0.4,-1.0): rep('F(d0<=1)=%.1f'%F,{'B':0.5,'C':0.8,'F':F})
for G in (-1.0,-2.0): rep('G(last)=%.1f'%G,{'B':0.5,'C':0.8,'G':G})
for H in (-0.4,-1.0): rep('H(dh<=1)=%.1f'%H,{'B':0.5,'C':0.8,'H':H})
