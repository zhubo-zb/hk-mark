import json
from collections import defaultdict
exec(open('gen243.py').read().split('base_CR=CR')[0])
dr=json.load(open('ao_draws.json'))
def seg_of2(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i
def run(cut=11, add=2, a=8, k=50, kw=0, burn=300, blk=50, fw=300, feat=None):
    out=[];cur_s=0;C=None;F=None;O=None;Sm=None
    for i,r in enumerate(recs):
        if i>=burn and (i-burn)%blk==0:
            tp=defaultdict(lambda: defaultdict(float));tn=defaultdict(float)
            for j in range(i):
                tp[recs[j]['pos']][recs[j]['a']]+=1.0; tn[recs[j]['pos']]+=1.0
            C={}
            for p in range(1,7):
                N=tn[p]
                sm={s: sum(tp[p][c] for c in range(SEG[s][0],SEG[s][1]+1))/len(range(SEG[s][0],SEG[s][1]+1))/N for s in range(10)}
                C[p]={c:(tp[p][c]+k*sm[seg_of2(c)])/(N+k) for c in range(1,50)}
            Fc=defaultdict(int)
            for j in range(max(0,i-fw),i):
                for c in dr[j]['nums']: Fc[c]+=1
            m=sum(Fc.values())/49 or 1
            Fd={c:Fc.get(c,0)/m for c in range(1,50)}
            # 遗漏：距上次开出特码的期数（越小越"热"）
            last={}
            for j in range(i-1,-1,-1):
                cc=recs[j]['a']
                if cc not in last: last[cc]=i-j
            Od={c: last.get(c, 200) for c in range(1,50)}
            # 段级近期热度（近 120 期）
            Sg=defaultdict(int); ct=0
            for j in range(max(0,i-120),i):
                Sg[seg_of2(recs[j]['a'])]+=1; ct+=1
            Smd={s: Sg.get(s,0)/max(1,ct) for s in range(10)}
            F, O, Sm = Fd, Od, Smd
        if i<burn: continue
        sel=pick_f(r['pos'], r['hs']//10, r['hs']%10, {1,2,3})[1]
        pool=sorted(trim(r['pos'],codes(sel)))
        def sc(c):
            base=-C[r['pos']][c]*(1+a*(F[c]-1))
            if feat=='om': base*= (1+kw*(1-O[c]/60))
            elif feat=='seg': base*= (1+kw*(Sm[seg_of2(c)]*10-1))
            return base
        cd=sorted(sorted(pool,key=sc)[:cut]+sorted([c for c in range(1,50) if c not in pool],key=sc)[:add])
        if cur_s>=2: cd=rescue_v(r, pool, 3+cur_s)
        hh=r['a'] in cd; out.append((r,cd,hh)); cur_s=0 if hh else cur_s+1
    return out
def rep(t,o):
    n=len(o);hit=sum(x[2] for x in o);net=sum((47-len(cd)) if h else -len(cd) for r,cd,h in o)
    r26=[x for x in o if x[0]['d'].startswith('2026')]
    p25=[x for x in o if x[0]['d'].startswith('2025')]
    print('%-16s %d期 %.2f%% 净%+5d 均%.2f | 26 %.2f%% 中%d | 25 净%+d'%(t,n,100*hit/n,net,
        sum(len(cd) for r,cd,h in o)/n, 100*sum(x[2] for x in r26)/len(r26), sum(x[2] for x in r26),
        sum((47-len(cd)) if h else -len(cd) for r,cd,h in p25)))
