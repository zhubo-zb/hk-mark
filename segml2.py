import numpy as np, json, pickle
src=open('gen323.py').read().split("out=[];cur_s=0")[0]
exec(src)
from sklearn.ensemble import HistGradientBoostingClassifier
N=len(recs); SS=10
zs=[zhi(recs[i]['pa'],recs[i]['d']) if recs[i]['pa'] else None for i in range(N)]
zl=sorted(set([z for z in zs if z is not None])); ZIDX={z:i for i,z in enumerate(zl)}
cum=np.zeros((N+1,SS))
cg=np.zeros((5,N+1,SS))
zc=np.zeros((len(zl),7,N+1,SS))
hkc=np.zeros((50,N+1,SS))
for i in range(N):
    cum[i+1]=cum[i]; cum[i+1][recs[i]['sg']]+=1
    cg[:,i+1]=cg[:,i]; cg[recs[i]['hs']//10,i+1][recs[i]['sg']]+=1
    zc[:,:,i+1]=zc[:,:,i]
    if zs[i]: zc[ZIDX[zs[i]],recs[i]['pos'],i+1][recs[i]['sg']]+=1
    hkc[:,i+1]=hkc[:,i]; hkc[recs[i]['hs'],i+1][recs[i]['sg']]+=1
def feat(i):
    r=recs[i]; f=[]
    f+= [1.0 if r['pos']==p else 0.0 for p in range(1,7)]
    f+= [1.0 if r['hs']//10==k else 0.0 for k in range(5)]
    f+= [r['hs']%10/9.0]
    f+= [1.0 if (zs[i-1]==z) else 0.0 for z in zl] if i>0 else [0.0]*len(zl)
    f+= [1.0 if (i>0 and recs[i-1]['sg']==s) else 0.0 for s in range(SS)]
    f+= [1.0 if (i>1 and recs[i-2]['sg']==s) else 0.0 for s in range(SS)]
    c7=np.zeros(SS)
    if i>0:
        for c in range(1,50):
            pass
    f+= list(c7)
    v=zc[ZIDX[zs[i-1]],r['pos'],i] if (i>0 and zs[i-1]) else np.zeros(SS)
    f+= list(v/(v.sum() or 1))
    v=hkc[r['hs'],i]; f+= list(v/(v.sum() or 1))
    g=r['hs']//10
    v=(0.3*cum[i]/max(1,min(i,1600)) + 0.7*(cg[g,i]/(cg[g,i].sum() or 1)))
    f+= list(v)
    v=cum[i]-cum[max(0,i-300)]
    f+= list(v/(v.sum() or 1))
    return f
X=np.array([feat(i) for i in range(N)]); y=np.array([recs[i]['sg'] for i in range(N)])
print('X',X.shape)
BURN=300; STEP=200
probs=np.zeros((N,SS))
for st in range(BURN,N,STEP):
    en=min(st+STEP,N)
    m=HistGradientBoostingClassifier(max_iter=150,learning_rate=0.08,max_depth=6,min_samples_leaf=30,random_state=0)
    m.fit(X[max(0,st-1500):st],y[max(0,st-1500):st])
    probs[st:en]=m.predict_proba(X[st:en])
np.save('/tmp/probs.npy',probs)
for k in [3,4,5,6]:
    hit=0
    for i in range(BURN,N):
        sel=list(np.argsort(-probs[i])[:k])
        hit+= recs[i]['sg'] in sel
    print('top%d 段命中 %d/%d %.2f%%'%(k,hit,N-BURN,100*hit/(N-BURN)))
