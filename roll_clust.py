import json, numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
from collections import defaultdict
exec(open('gen243.py').read().split('base_CR=CR')[0])
dr=json.load(open('ao_draws.json'))
def seg_of2(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i
def rk(d):
    cs=sorted(d,key=lambda c:d[c],reverse=True)
    return {c:(len(d)-i)/len(d) for i,c in enumerate(cs)}
def ctab(idx,k=50,win=None):
    tp=defaultdict(lambda: defaultdict(float));tn=defaultdict(float)
    lo=0 if win is None else max(0,idx-win)
    for j in range(lo,idx):
        rr=recs[j];tp[rr['pos']][rr['a']]+=1.0;tn[rr['pos']]+=1.0
    out={}
    for p in range(1,7):
        N=tn[p] or 1
        out[p]={c:(tp[p][c]+k)/N for c in range(1,50)}
    return out
def clusters(idx, k=10):
    N=49; co=np.zeros((N,N))
    for j in range(idx):
        s=[c-1 for c in dr[j]['nums']]+[dr[j]['sp']-1]
        for a in s:
            for b in s:
                if a!=b: co[a][b]+=1
    np.fill_diagonal(co,0)
    if co.sum()==0: return [list(range(1,50))]*k
    norm=np.sqrt((co**2).sum(1)); norm[norm==0]=1
    sim=co/(norm[:,None]*norm[None,:]); D=1-sim; np.fill_diagonal(D,0)
    Z=linkage(squareform(D,checks=False),method='average')
    lab=fcluster(Z,k,criterion='maxclust')
    out=defaultdict(list)
    for c,l in enumerate(lab,1): out[l].append(c)
    return list(out.values())
def RUN(k=50,ntake=4,wREP=0.9,FW=300,burn=300,blk=50,seedk=10):
    out=[];cur_s=0;C=F=CL=None;L1=set()
    for i,r in enumerate(recs):
        if i>=burn and (i-burn)%blk==0:
            C=ctab(i,k);CL=clusters(i,seedk)
            Fc=defaultdict(int)
            for j in range(max(0,i-FW),i):
                for c in dr[j]['nums']:Fc[c]+=1
            m=sum(Fc.values())/49 or 1;F={c:Fc.get(c,0)/m for c in range(1,50)}
            L1=set(dr[i-1]['nums'])
        if i<burn: continue
        pos=r['pos']
        Cpos=C[pos]
        hot=sorted(range(len(CL)),key=lambda z:-sum(Cpos[c] for c in CL[z]))
        allc=sorted(sum([CL[z] for z in hot[:ntake]],[]))
        rA=rk({c:Cpos[c] for c in range(1,50)});rF=rk({c:F[c] for c in range(1,50)})
        def sc(c):
            v=rA[c]+rF[c]
            if c in L1: v-=wREP*rA[c]
            return -v
        cd=sorted(sorted(allc,key=sc)[:13])
        cd=rescue_v(r,cd,3+cur_s) if cur_s>=2 else cd
        hh=r['a'] in cd;out.append((r,cd,hh));cur_s=0 if hh else cur_s+1
    return out
def rep(t,o):
    n=len(o);hit=sum(x[2] for x in o);net=sum((47-len(cd)) if h else -len(cd) for r,cd,h in o)
    r26=[x for x in o if x[0]['d'].startswith('2026')];p25=[x for x in o if x[0]['d'].startswith('2025')]
    print('%-22s %d期 %.2f%% 净%+5d 均%.2f | 26 %.2f%% 中%d | 25净%+d'%(t,n,100*hit/n,net,
        sum(len(cd) for r,cd,h in o)/n,100*sum(x[2] for x in r26)/len(r26),sum(x[2] for x in r26),
        sum((47-len(cd)) if h else -len(cd) for r,cd,h in p25)))
