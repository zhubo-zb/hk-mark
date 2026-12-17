import json,numpy as np
rows=json.load(open('/tmp/feat3.json'))
groups={}
for r in rows: groups.setdefault((r['d'],r['p']),[]).append(r)
keys=sorted(groups,key=lambda k:(k[0],int(k[1])))
ks=[k for k in keys if any(x['hit']==1 for x in groups[k])]
P=[];dates=[]
for k in ks:
    g=groups[k]
    P.append(dict(sc=np.array([r['sc'] for r in g]),tail=np.array([r['tail'] for r in g],float),
      zod=np.array([r['zod'] for r in g],float),pn=np.array([r['pn'] for r in g],float),
      dh=np.array([r['dh'] for r in g],float),d0=np.array([r['d0'] for r in g],float),
      pool=np.array([r['pool'] for r in g],bool),act=[j for j,r in enumerate(g) if r['hit']==1][0]))
    dates.append(k[0])
segs=[[i for i,d in enumerate(dates) if d<c] for c in ('2024-01-01','2025-07-01')]+[[i for i,d in enumerate(dates) if d>='2025-07-01']]
def go(wpn=0,wdh=0,dhcond=1):
    def hitlist(idx):
        h=0
        for i in idx:
            p=P[i]
            u=-p['sc']+0.5*p['tail']+0.8*p['zod']+wpn*p['pn']+wdh*(p['dh']<=dhcond).astype(float)
            ids=np.where(p['pool'])[0]
            h+=int(p['act'] in ids[np.argsort(-u[ids])[:24]])
        return h
    return hitlist(range(len(P))), [hitlist(x) for x in segs]
for wpn in (0,-0.2,-0.4,-0.6,0.2):
    f,s=go(wpn=wpn); print('pn=%.1f'%wpn, round(100*f/len(P),2), [round(100*x/len(P)*0+s[segs.index(x)]/0,2) if False else '' for x in []], end='')
    print(' segs',[round(100*s[j]/len(segs[j]),2) for j in range(3)])
for wdh in (-0.2,-0.3,-0.4):
    f,s=go(wdh=wdh,dhcond=2); print('dh<=2 %.1f'%wdh, round(100*f/len(P),2),' segs',[round(100*s[j]/len(segs[j]),2) for j in range(3)])
for wdh in (-0.2,-0.3):
    f,s=go(wdh=wdh,dhcond=0); print('dh==0 %.1f'%wdh, round(100*f/len(P),2),' segs',[round(100*s[j]/len(segs[j]),2) for j in range(3)])
