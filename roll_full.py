import json
from collections import defaultdict
exec(open('gen243.py').read().split('base_CR=CR')[0])
dr=json.load(open('ao_draws.json'))
def seg_of2(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i
def runf(cut=11,add=2,a=8,k=50,burn=300,blk=50,fw=300,feat=None,kw=0.0):
    out=[];cur_s=0;C=F=O=SM=Rr=None
    for i,r in enumerate(recs):
        if i>=burn and (i-burn)%blk==0:
            tp=defaultdict(lambda: defaultdict(float));tn=defaultdict(float);rg=defaultdict(lambda: defaultdict(float));gn=defaultdict(float)
            for j in range(i):
                rr=recs[j]
                tp[rr['pos']][rr['a']]+=1.0; tn[rr['pos']]+=1.0
                rg[rr['hs']//10][rr['sg']]+=1.0; gn[rr['hs']//10]+=1.0
            C={}
            for p in range(1,7):
                N=tn[p]
                sm={s: sum(tp[p][c] for c in range(SEG[s][0],SEG[s][1]+1))/len(range(SEG[s][0],SEG[s][1]+1))/N for s in range(10)}
                C[p]={c:(tp[p][c]+k*sm[seg_of2(c)])/(N+k) for c in range(1,50)}
            Rr={g:{s:rg[g][s]/gn[g] for s in range(10)} for g in range(5)}
            Fc=defaultdict(int)
            for j in range(max(0,i-fw),i):
                for c in dr[j]['nums']: Fc[c]+=1
            m=sum(Fc.values())/49 or 1
            F={c:Fc.get(c,0)/m for c in range(1,50)}
            last={}
            for j in range(i-1,-1,-1):
                if recs[j]['a'] not in last: last[recs[j]['a']]=i-j
            O={c:last.get(c,200) for c in range(1,50)}
            Sg=defaultdict(int);ct=0
            for j in range(max(0,i-120),i): Sg[recs[j]['sg']]+=1;ct+=1
            SM={s:Sg.get(s,0)/max(1,ct) for s in range(10)}
        if i<burn: continue
        pos=r['pos'];g=r['hs']//10;gw=r['hs']%10
        if pos<=3 and g>=3 and gw<=4: sel=[0,1,8,9]
        elif pos>=5: sel=list(ns['POSPOOL'][pos])
        else:
            base=list(PJ[pos]);order=sorted(range(10),key=lambda s:-Rr[g][s])
            low=min(base,key=lambda s:Rr[g][s])
            if pos in {1,2,3}:
                o2=[s for s in order if s not in base];sel=[o2[0] if s==low else s for s in base]
            else:
                t=order[0];sel=base if t in base else [t if s==low else s for s in base]
        allc=codes(sel)
        def sc(c):
            b=-C[pos][c]*(1+a*(F[c]-1))
            if feat=='om': b*=(1+kw*(1-O[c]/60))
            elif feat=='seg': b*=(1+kw*(SM[seg_of2(c)]*10-1))
            return b
        b13=sorted(allc,key=sc)[:13]
        cd=sorted(b13[:cut]+sorted([c for c in range(1,50) if c not in b13],key=sc)[:add]) if add else sorted(b13)
        if cur_s>=2: cd=rescue_v(r,b13,3+cur_s)
        hh=r['a'] in cd; out.append((r,cd,hh)); cur_s=0 if hh else cur_s+1
    return out
def rep(t,o):
    n=len(o);hit=sum(x[2] for x in o);net=sum((47-len(cd)) if h else -len(cd) for r,cd,h in o)
    r26=[x for x in o if x[0]['d'].startswith('2026')];p25=[x for x in o if x[0]['d'].startswith('2025')]
    print('%-16s %d期 %.2f%% 净%+5d 均%.2f | 26 %.2f%% 中%d | 25净%+d'%(t,n,100*hit/n,net,
        sum(len(cd) for r,cd,h in o)/n,100*sum(x[2] for x in r26)/len(r26),sum(x[2] for x in r26),
        sum((47-len(cd)) if h else -len(cd) for r,cd,h in p25)))
