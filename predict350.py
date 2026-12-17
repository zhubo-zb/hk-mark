exec(open('gen301.py').read().split("out=[]")[0])
N=len(recs)
CA=ctab(N,K);CB=ctab(N,K,1600);CC=ctab(N,K,800)
Fc=defaultdict(int)
for j in range(max(0,len(dr)-FW),len(dr)):
    for c in dr[j]['nums']: Fc[c]+=1
m=sum(Fc.values())/49;F={c:Fc.get(c,0)/m for c in range(1,50)}
rg=defaultdict(lambda: defaultdict(float));gn=defaultdict(float)
for rr in recs: rg[rr['hs']//10][rr['sg']]+=1.0;gn[rr['hs']//10]+=1.0
Rr={g:{s:rg[g][s]/gn[g] for s in range(10)} for g in range(5)}
nm=dr[-1]['nums']
cnt=defaultdict(int)
for j in range(max(0,len(dr)-MW),len(dr)):
    for c in dr[j]['nums']: cnt[c]+=1
    cnt[dr[j]['sp']]+=1
pos=2; hs=13; g=hs//10
base=list(PJJ[pos]);order=sorted(range(10),key=lambda s:-Rr[g][s]);low=min(base,key=lambda s:Rr[g][s]);t=order[0]
sel=base if (pos==3 or t in base) else [t if s==low else s for s in base]
allc=codes(sel)
rA=rk({c:CA[pos][c] for c in range(1,50)});rB=rk({c:CB[pos][c] for c in range(1,50)})
rC=rk({c:CC[pos][c] for c in range(1,50)});rF=rk({c:F[c] for c in range(1,50)})
L1=set(dr[-1]['nums']);LP={dr[-k2]['sp']:w for k2,w in LAG}
W=0.4,0.3,0.3
def sc(c):
    v=W[0]*rA[c]+W[1]*rB[c]+W[2]*rC[c]+rF[c]
    if c in L1: v-=WREP*rA[c]
    if c in LP: v-=LP[c]*rA[c]
    if c==nm[1]: v+=WN2*rF[c]
    elif abs(c-nm[1])==1: v+=WN2PM*rF[c]
    if c==nm[0]: v+=WN1*rF[c]
    if c==nm[4]: v+=WN5*rF[c]
    n=cnt[c]
    v+= WC0 if n==0 else (WC3 if n>=3 else 0.0)
    _d0=min(abs(c-dr[-1]['sp']),49-abs(c-dr[-1]['sp']))
    if _d0==1: v-=0.20*rA[c]
    return -v
orderd=sorted(allc,key=sc)
cd=list(orderd[:11]);cand=orderd[11:15];cand.sort(key=lambda c:cnt[c]);cd+=cand[:3]
print('池',sorted(allc))
print('全序',[(c,round(sc(c),3)) for c in orderd])
print('350 =>',' '.join('%02d'%c for c in sorted(cd)))
