import numpy as np, json
src=open('gen323.py').read().split("out=[];cur_s=0")[0]
exec(src)
N=len(recs)
SS=10
def segi(x): return x
# cumulative counts
cum=np.zeros((N+1,SS))
for i in range(N): 
    cum[i+1]=cum[i]; cum[i+1][recs[i]['sg']]+=1
# (g,s) counts: g = hs//10
cg=np.zeros((5,N+1,SS))
for i in range(N):
    cg[:,i+1]=cg[:,i]; cg[recs[i]['hs']//10,i+1][recs[i]['sg']]+=1
# zodiac,pos counts
zc=np.zeros((12,7,N+1,SS))   # zodiac index 0..11, pos 1..6
def zidx(pa,d):
    z=zhi(pa,d); return z
ZMAP={}
zs=[zhi(recs[i]['pa'],recs[i]['d']) if recs[i]['pa'] else None for i in range(N)]
zl=sorted(set([z for z in zs if z is not None]))
ZIDX={z:i for i,z in enumerate(zl)}
for i in range(N):
    zc[:,:,i+1]=zc[:,:,i]
    z=zs[i]
    if z is not None: zc[ZIDX[z],recs[i]['pos'],i+1][recs[i]['sg']]+=1
hk=[np.zeros(SS) for _ in range(50)]
hkc=np.zeros((50,N+1,SS))
for i in range(N):
    hkc[:,i+1]=hkc[:,i]; hkc[recs[i]['hs'],i+1][recs[i]['sg']]+=1
print('cum done')
