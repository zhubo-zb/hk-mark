import json,numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
rows=json.load(open('/tmp/feat2.json'))
groups={}
for r in rows: groups.setdefault((r['d'],r['p']),[]).append(r)
keys=sorted(groups,key=lambda k:(k[0],int(k[1])))
G=[groups[k] for k in keys if any(x['hit']==1 for x in groups[k])]
def F(g):
    n=len(g); A=np.zeros((n,11))
    sc=np.array([r['sc'] for r in g]); A[:,0]=sc
    A[:,1]=np.array([r['tail'] for r in g]); A[:,2]=np.array([r['zod'] for r in g])
    A[:,3]=np.array([r['tq'] for r in g]); A[:,4]=np.array([r['qv'] for r in g])
    A[:,5]=np.array([r['d0'] for r in g]); A[:,6]=np.array([r['dh'] for r in g])
    A[:,7]=np.array([r['rk'] for r in g]); A[:,8]=np.array([r['seg'] for r in g])
    A[:,9]=np.array([r['pos'] for r in g]); A[:,10]=np.array([r['cs'] for r in g])
    return A
Xtr=[];ytr=[];tot=0;n=0
for i in range(0,len(G),100):
    tr=G[:max(i,1)]; te=G[i:i+100]
    if not te: continue
    Xtr=np.vstack([F(g) for g in tr]); ytr=np.concatenate([[r['hit'] for r in g] for g in tr])
    m=HistGradientBoostingClassifier(max_iter=120,learning_rate=0.06,max_leaf_nodes=15,l2_regularization=1.0,random_state=0)
    m.fit(Xtr,ytr)
    for g in te:
        A=F(g); pr=m.predict_proba(A)[:,1]
        pool=np.array([r['pool'] for r in g],bool); ids=np.where(pool)[0]
        top=ids[np.argsort(-pr[ids])[:24]]
        act=[j for j,r in enumerate(g) if r['hit']==1][0]
        tot+=int(act in top); n+=1
print('GBM 24码', n, tot, round(100*tot/n,2))
