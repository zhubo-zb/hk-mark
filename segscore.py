import numpy as np, json, itertools
src=open('gen323.py').read().split("out=[];cur_s=0")[0]
exec(src)
N=len(recs);SS=10
zs=[zhi(recs[i]['pa'],recs[i]['d']) if recs[i]['pa'] else None for i in range(N)]
zl=sorted(set(z for z in zs if z is not None));ZIDX={z:i for i,z in enumerate(zl)}
cg=np.zeros((5,N+1,SS)); zc=np.zeros((len(zl),7,N+1,SS)); hkc=np.zeros((50,N+1,SS)); cum=np.zeros((N+1,SS))
for i in range(N):
    cum[i+1]=cum[i]; cum[i+1][recs[i]['sg']]+=1
    cg[:,i+1]=cg[:,i]; cg[recs[i]['hs']//10,i+1][recs[i]['sg']]+=1
    zc[:,:,i+1]=zc[:,:,i]
    if zs[i]: zc[ZIDX[zs[i]],recs[i]['pos'],i+1][recs[i]['sg']]+=1
    hkc[:,i+1]=hkc[:,i]; hkc[recs[i]['hs'],i+1][recs[i]['sg']]+=1
BURN=300
def comps(i):
    r=recs[i]; g=r['hs']//10; pos=r['pos']
    # PJJ membership
    pj=np.zeros(SS); 
    for s in PJJ[pos]: pj[s]=1.0
    v=zc[ZIDX[zs[i-1]],pos,i] if (i>0 and zs[i-1]) else np.zeros(SS); zp=v/(v.sum() or 1)
    v=hkc[r['hs'],i]; hp=v/(v.sum() or 1)
    rr=0.3*cum[i][:]/max(1,min(i,1600)) + 0.7*(cg[g,i]/(cg[g,i].sum() or 1))
    r300=cum[i]-cum[max(0,i-300)]; r3=r300/(r300.sum() or 1)
    return pj,zp,hp,rr,r3
cache=[None]*N
for i in range(BURN,N): cache[i]=comps(i)
def acc(w):
    h=0
    for i in range(BURN,N):
        pj,zp,hp,rr,r3=cache[i]
        sc=w[0]*pj+w[1]*zp+w[2]*hp+w[3]*rr+w[4]*r3
        sel=np.argsort(-sc)[:4]
        h+= recs[i]['sg'] in sel
    return h
best=(0,None)
import sys
grid=[]
for a in [1.0,2.0,3.0]:
    for b in [0,0.5,1.0,2.0]:
        for c in [0,0.5,1.0]:
            for d in [0,0.3,0.6,1.0]:
                for e in [0,0.3,0.6]:
                    grid.append((a,b,c,d,e))
base=acc((1.0,0,0,0,0))
print('PJJ only %.2f%%'%(100*base/(N-BURN)))
res=[]
for w in grid:
    h=acc(w)
    res.append((h,w))
res.sort(reverse=True)
for h,w in res[:12]: print('%.2f%%'%(100*h/(N-BURN)), w)
