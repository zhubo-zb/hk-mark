import json,numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
rows=json.load(open('/tmp/feat4.json'))
G=[]
for r in rows: 
    pass
groups={}
for r in rows: groups.setdefault((r['d'],r['p']),[]).append(r)
ks=[k for k in sorted(groups,key=lambda k:(k[0],int(k[1]))) if any(x['hit']==1 for x in groups[k])]
G=[groups[k] for k in ks]
def F(g):
    n=len(g); A=np.zeros((n,12))
    A[:,0]=[r['sc'] for r in g]; A[:,1]=[r['tail'] for r in g]; A[:,2]=[r['zod'] for r in g]
    A[:,3]=[r['tq'] for r in g]; A[:,4]=[r['qv'] for r in g]; A[:,5]=[r['d0'] for r in g]
    A[:,6]=[r['dh'] for r in g]; A[:,7]=[r['rk'] for r in g]; A[:,8]=[r['seg'] for r in g]
    A[:,9]=[r['pos'] for r in g]; A[:,10]=[r['cs'] for r in g]; A[:,11]=[r['hkn'] for r in g]
    return A
probs=np.zeros((len(G),49))
for i in range(0,len(G),100):
    tr=G[:max(i,1)]; te=G[i:i+100]
    if not te: break
    Xtr=np.vstack([F(g) for g in tr]); ytr=np.concatenate([[r['hit'] for r in g] for g in tr])
    m=HistGradientBoostingClassifier(max_iter=120,learning_rate=0.06,max_leaf_nodes=15,l2_regularization=1.0,random_state=0)
    m.fit(Xtr,ytr)
    for j,g in enumerate(te):
        probs[i+j]=m.predict_proba(F(g))[:,1]
np.save('/tmp/probs.npy',probs)
U=[]
for g in G:
    U.append(dict(sc=np.array([r['sc'] for r in g]),tail=np.array([r['tail'] for r in g],float),
      zod=np.array([r['zod'] for r in g],float),pool=np.array([r['pool'] for r in g],bool),
      act=[j for j,r in enumerate(g) if r['hit']==1][0]))
def acc(lam):
    h=0
    for i,p in enumerate(U):
        u=-p['sc']+0.5*p['tail']+0.8*p['zod']+lam*probs[i]
        ids=np.where(p['pool'])[0]
        h+=int(p['act'] in ids[np.argsort(-u[ids])[:24]])
    return h
print('λ=0', round(100*acc(0)/len(U),2))
for lam in (0.05,0.1,0.2,0.3,0.5,0.8,1.2):
    print('λ=%.2f'%lam, round(100*acc(lam)/len(U),2))
