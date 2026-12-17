import json,numpy as np
from sklearn.linear_model import LogisticRegression
rows=json.load(open('/tmp/feat.json'))
groups={}
for r in rows:
    k=(r['d'],r['p']); groups.setdefault(k,[]).append(r)
keys=sorted(groups, key=lambda k:(k[0],int(k[1])))
G=[]  # per group: dict arrays
for k in keys:
    rs=groups[k]
    G.append(rs)
NG=len(G)
def feats(g,use_pool):
    n=len(g); F=np.zeros((n,34))
    sc=np.array([r['sc'] for r in g]); pct=(sc.argsort().argsort()+1)/len(sc)
    pos=np.array([r['pos'] for r in g]); cs=np.minimum(np.array([r['cs'] for r in g]),3)
    for j,r in enumerate(g):
        F[j,0]=pct[j]; F[j,1]=r['sc']; F[j,2]=r['tail']; F[j,3]=r['zod']
        F[j,4]=r['rk']; F[j,5]=r['pool']; F[j,6]=r['seg']/9.0
        F[j,7+(pos[j]-1)]=1; F[j,13+cs[j]]=1; F[j,17+r['seg']]=1
        F[j,27]=r['c']/49.0
    return F
def evalk(trainG,testG,k=24,mode='pool'):
    Xtr=np.vstack([feats(g,0) for g in trainG]); ytr=np.concatenate([[r['hit'] for r in g] for g in trainG])
    m=LogisticRegression(max_iter=400,C=1.0)
    m.fit(Xtr,ytr)
    hit=0
    for g in testG:
        F=feats(g,1); pr=m.predict_proba(F)[:,1]
        mask=np.array([r['pool'] for r in g])==1 if mode=='pool' else np.ones(len(g),bool)
        idx=np.where(mask)[0]
        top=idx[np.argsort(-pr[idx])[:k]]
        hs=[j for j,r in enumerate(g) if r['hit']==1]
        if not hs: continue
        act=hs[0]
        hit+= int(act in top)
    return hit,len([g for g in testG if any(r['hit']==1 for r in g)])
res={}
for mode in ('pool','all'):
    tot=0;n=0
    for i in range(0,NG,100):
        tr=G[:max(i,1)]; te=G[i:i+100]
        if len(te)==0: continue
        h,c=evalk(tr,te,24,mode); tot+=h; n+=c
    res[mode]=(tot,n,round(100.0*tot/n,2))
print('groups',NG)
print(res)
