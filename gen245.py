from collections import defaultdict
exec(open('gen243.py').read().split("base_CR=CR")[0])
base_CR=CR
def mk(k=0, half=0, two=False):
    out={}
    for p in range(1,7):
        h=defaultdict(float); n=0.0
        for i,r in enumerate(recs):
            if r['pos']!=p: continue
            w=1.0 if not half else 0.5**((len(recs)-1-i)/half)
            h[r['a']]+=w; n+=w
        glob=sum(h.values())/49/n
        segmean={}
        for s in range(10):
            cs=[c for c in range(SEG[s][0],SEG[s][1]+1)]
            sm=sum(h[c] for c in cs)/len(cs)/n
            segmean[s]= (sm*40+glob*2)/42 if two else sm
        out[p]={c:(h[c]+k*segmean[seg_of(c)])/(n+k) if k else h[c]/n for c in range(1,50)}
    return out
def calc2(v):
    out=[];cur_s=0
    for r in recs:
        b13=trim(r['pos'],codes(pick_f(r['pos'], r['hs']//10, r['hs']%10, v)[1]))
        pool=sorted(b13)
        cd=sorted(sorted(pool,key=lambda c:-CR[r['pos']][c])[:11]+
                  sorted([c for c in range(1,50) if c not in pool],key=lambda c:-CR[r['pos']][c])[:2])
        if cur_s>=2: cd=rescue_v(r, b13, 3+cur_s)
        h=r['a'] in cd; out.append((r,cd,h)); cur_s=0 if h else cur_s+1
    return out
def ev(tag):
    res=calc2({1,2,3})
    n=len(res); hit=sum(x[2] for x in res)
    net=sum((47-len(cd)) if h else -len(cd) for _,cd,h in res)
    r26=[x for x in res if x[0]['d'].startswith('2026')]
    print('%-28s 全 %.2f%% 净%+6d | 2026 %.2f%% 中%d/%d'%(tag,100*hit/n,net,100*sum(x[2] for x in r26)/len(r26),sum(x[2] for x in r26),len(r26)))
for k in [0,10,20,30,40,50,60,80,120,200]:
    CR=mk(k=k); ev('k=%d'%k)
print()
for hf in [300,600,1200,2400]:
    CR=mk(k=50,half=hf); ev('k50+半衰%d'%hf)
print()
for k in [30,50,80]:
    CR=mk(k=k,two=True); ev('两级收缩k=%d'%k)
