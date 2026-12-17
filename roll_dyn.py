import json
from collections import defaultdict
exec(open('gen243.py').read().split('base_CR=CR')[0])
dr=json.load(open('ao_draws.json'))
def seg_of2(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i
def R(k=50,a=4,burn=300,blk=50,fw=300,nseg=None,nsg_by=None,cut=13):
    out=[];cur_s=0;C=F=Rr=None
    for i,r in enumerate(recs):
        if i>=burn and (i-burn)%blk==0:
            tp=defaultdict(lambda: defaultdict(float));tn=defaultdict(float);rg=defaultdict(lambda: defaultdict(float));gn=defaultdict(float)
            for j in range(i):
                rr=recs[j];tp[rr['pos']][rr['a']]+=1.0;tn[rr['pos']]+=1.0
                rg[rr['hs']//10][rr['sg']]+=1.0;gn[rr['hs']//10]+=1.0
            C={}
            for p in range(1,7):
                N=tn[p];sm={s:sum(tp[p][c] for c in range(SEG[s][0],SEG[s][1]+1))/len(range(SEG[s][0],SEG[s][1]+1))/N for s in range(10)}
                C[p]={c:(tp[p][c]+k*sm[seg_of2(c)])/(N+k) for c in range(1,50)}
            Rr={g:{s:rg[g][s]/gn[g] for s in range(10)} for g in range(5)}
            Fc=defaultdict(int)
            for j in range(max(0,i-fw),i):
                for c in dr[j]['nums']:Fc[c]+=1
            m=sum(Fc.values())/49 or 1;F={c:Fc.get(c,0)/m for c in range(1,50)}
        if i<burn: continue
        pos=r['pos'];g=r['hs']//10
        if pos<=3 and g>=3 and r['hs']%10<=4: sel=[0,1,8,9]
        elif pos>=5: sel=list(ns['POSPOOL'][pos])
        else:
            base=list(PJ[pos]);order=sorted(range(10),key=lambda s:-Rr[g][s]);low=min(base,key=lambda s:Rr[g][s]);t=order[0]
            sel=base if t in base else [t if s==low else s for s in base]
            n = nsg_by(pos,g) if nsg_by else (nseg or 4)
            if n!=4 and not (pos<=3 and g>=3 and r['hs']%10<=4):
                sel=sorted(range(10),key=lambda s:-Rr[g][s])[:n]
        allc=codes(sel)
        sc=lambda c: -C[pos][c]*(1+a*(F[c]-1))
        b13=sorted(sorted(allc,key=sc)[:cut])
        if cur_s>=2: cd=rescue_v(r,b13,3+cur_s)
        else: cd=b13
        hh=r['a'] in cd;out.append((r,cd,hh));cur_s=0 if hh else cur_s+1
    return out
def rep(t,o):
    n=len(o);hit=sum(x[2] for x in o);net=sum((47-len(cd)) if h else -len(cd) for r,cd,h in o)
    r26=[x for x in o if x[0]['d'].startswith('2026')];p25=[x for x in o if x[0]['d'].startswith('2025')]
    print('%-14s %d期 %.2f%% 净%+5d 均%.2f | 26 %.2f%% 中%d | 25净%+d'%(t,n,100*hit/n,net,
        sum(len(cd) for r,cd,h in o)/n,100*sum(x[2] for x in r26)/len(r26),sum(x[2] for x in r26),
        sum((47-len(cd)) if h else -len(cd) for r,cd,h in p25)))
