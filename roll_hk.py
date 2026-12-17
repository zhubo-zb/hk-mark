import json
from collections import defaultdict
exec(open('gen243.py').read().split('base_CR=CR')[0])
dr=json.load(open('ao_draws.json'))
hk=json.load(open('hk_draws.json'))
hk=sorted([h for h in hk if h['date']>='1970-01-01'], key=lambda x:x['date'])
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
        sm={s:sum(tp[p][c] for c in range(SEG[s][0],SEG[s][1]+1))/len(range(SEG[s][0],SEG[s][1]+1))/N for s in range(10)}
        out[p]={c:(tp[p][c]+k*sm[seg_of2(c)])/(N+k) for c in range(1,50)}
    return out
def hkfreq(before_date, win=None):
    hs=[h for h in hk if h['date']<before_date]
    if win: hs=hs[-win:]
    f=defaultdict(int)
    for h in hs: f[h['sp']]+=1
    n=max(1,len(hs)); return {c:f.get(c,0)/n for c in range(1,50)}, n
def RUN(wHK=0.0,hkwin=None,burn=300,blk=50,FW=300,k=50,wREP=0.9):
    out=[];cur_s=0;CA=CB=CC=F=Rr=L1=HK=None
    for i,r in enumerate(recs):
        if i>=burn and (i-burn)%blk==0:
            CA=ctab(i,k);CB=ctab(i,k,1600);CC=ctab(i,k,800)
            rg=defaultdict(lambda: defaultdict(float));gn=defaultdict(float)
            for j in range(i):
                rr=recs[j];rg[rr['hs']//10][rr['sg']]+=1.0;gn[rr['hs']//10]+=1.0
            Rr={g:{s:rg[g][s]/gn[g] for s in range(10)} for g in range(5)}
            Fc=defaultdict(int)
            for j in range(max(0,i-FW),i):
                for c in dr[j]['nums']:Fc[c]+=1
            m=sum(Fc.values())/49 or 1;F={c:Fc.get(c,0)/m for c in range(1,50)}
            L1=set(dr[i-1]['nums'])
            if wHK: HK,_=hkfreq(r['d'],hkwin)
        if i<burn: continue
        pos=r['pos'];g=r['hs']//10
        if pos<=3 and g>=3 and r['hs']%10<=4: sel=[0,1,8,9]
        elif pos>=5: sel=list(ns['POSPOOL'][pos])
        else:
            base=list(PJ[pos]);order=sorted(range(10),key=lambda s:-Rr[g][s]);low=min(base,key=lambda s:Rr[g][s]);t=order[0]
            sel=base if t in base else [t if s==low else s for s in base]
        allc=codes(sel)
        rA=rk({c:CA[pos][c] for c in range(1,50)});rB=rk({c:CB[pos][c] for c in range(1,50)})
        rC=rk({c:CC[pos][c] for c in range(1,50)});rF=rk({c:F[c] for c in range(1,50)})
        rH=rk(HK) if wHK else None
        def sc(c):
            v=0.4*rA[c]+0.3*rB[c]+0.3*rC[c]+rF[c]
            if wHK: v+=wHK*rH[c]
            if c in L1: v-=wREP*rA[c]
            return -v
        cd=sorted(sorted(allc,key=sc)[:13])
        cd=rescue_v(r,cd,3+cur_s) if cur_s>=2 else cd
        hh=r['a'] in cd;out.append((r,cd,hh));cur_s=0 if hh else cur_s+1
    return out
def rep(t,o):
    n=len(o);hit=sum(x[2] for x in o);net=sum((47-len(cd)) if h else -len(cd) for r,cd,h in o)
    r26=[x for x in o if x[0]['d'].startswith('2026')];p25=[x for x in o if x[0]['d'].startswith('2025')]
    print('%-22s %d期 %.2f%% 净%+5d | 26 %.2f%% 中%d | 25净%+d'%(t,n,100*hit/n,net,
        100*sum(x[2] for x in r26)/len(r26),sum(x[2] for x in r26),
        sum((47-len(cd)) if h else -len(cd) for r,cd,h in p25)))
