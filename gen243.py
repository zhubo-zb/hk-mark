import json
from collections import defaultdict
exec(open('gen224.py').read().split("def calc(v)")[0])
def seg_of(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i
hit=defaultdict(lambda: defaultdict(int)); tot=defaultdict(int)
for r in recs:
    hit[r['pos']][r['a']]+=1; tot[r['pos']]+=1
def cr_shrunk(k):
    out={}
    for p in range(1,7):
        n=tot[p] or 1
        segmean={s: sum(hit[p].get(c,0) for c in range(SEG[s][0],SEG[s][1]+1))/len(range(SEG[s][0],SEG[s][1]+1))/n for s in range(10)}
        out[p]={c: (hit[p].get(c,0)+k*segmean[seg_of(c)])/(n+k) for c in range(1,50)}
    return out
def calc2(v):
    out=[];cur_s=0
    force=v if isinstance(v,set) else set()
    for r in recs:
        b13=trim(r['pos'],codes(pick_f(r['pos'], r['hs']//10, r['hs']%10, force)[1]))
        pool=sorted(b13)
        cd=sorted(sorted(pool,key=lambda c:-CR[r['pos']][c])[:11]+
                  sorted([c for c in range(1,50) if c not in pool],key=lambda c:-CR[r['pos']][c])[:2])
        if cur_s>=2: cd=rescue_v(r, b13, 3+cur_s)
        h=r['a'] in cd; out.append((r,cd,h,len(cd)<=13)); cur_s=0 if h else cur_s+1
    return out
def stats(res, yf=None):
    xs=[x for x in res if (not yf or x[0]['d'].startswith(yf))]
    n=len(xs); h=sum(x[2] for x in xs)
    n13=sum(1 for x in xs if x[3]); h13=sum(1 for x in xs if x[3] and x[2])
    return dict(rate=100*h/n, hit=h, n=n, h13=h13, n13=n13, nr=n-n13, hr=h-h13)
import copy
base_CR=CR
for k in (0,50,300,1000):
    if k: CR=cr_shrunk(k)
    else: CR=base_CR
    res=calc2({1,2,3}); s=stats(res); s26=stats(res,'2026')
    net=sum((47-len(cd)) if h else -len(cd) for _,cd,h,_ in res)
    print('收缩k=%-4d 全 %.2f%% 均%.2f 净%+d | 2026 %.2f%% 中%d/%d 13档%d/%d 救援%d/%d'%(
        k, s['rate'], sum(len(cd) for _,cd,_,_ in res)/len(res), net,
        s26['rate'], s26['hit'], s26['n'], s26['h13'], s26['n13'], s26['hr'], s26['nr']))
