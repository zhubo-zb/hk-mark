import json
from collections import defaultdict
exec(open('gen241.py').read().split("def run_with")[0])
def pick_k(pos, g, gw, k):
    if pos<=3 and g>=3 and gw<=4:
        base=[0,1,8,9]; order=sorted(range(10), key=lambda i:-R[g][i])
        rest=[s for s in order if s not in base]
        while len(base)<k and rest: base.append(rest.pop(0))
        return base
    if pos>=5:
        base=list(ns['POSPOOL'][pos]); order=sorted(range(10), key=lambda i:-R[g][i])
        rest=[s for s in order if s not in base]
        while len(base)<k and rest: base.append(rest.pop(0))
        return base
    base=list(PJ[pos]); order=sorted(range(10), key=lambda i:-R[g][i])
    low=min(base,key=lambda i:R[g][i]); out=[s for s in order if s not in base]
    if out: base=[out[0] if i==low else i for i in base]
    rest=[s for s in order if s not in base]
    while len(base)<k and rest: base.append(rest.pop(0))
    return base

def run2(k, CRT):
    hit=net=0;cur_s=0;sz=0
    for r in recs:
        sel=pick_k(r['pos'], r['hs']//10, r['hs']%10, k)
        pool=trim(r['pos'],codes(sel))
        cd=sorted(sorted(pool,key=lambda c:-CRT[r['pos']][c])[:11]+
                  sorted([c for c in range(1,50) if c not in pool],key=lambda c:-CRT[r['pos']][c])[:2])
        if cur_s>=2: cd=rescue_v(r, pool, 3+cur_s)
        h=r['a'] in cd; net+=(47-len(cd)) if h else -len(cd); hit+=h; sz+=len(cd)
        cur_s=0 if h else cur_s+1
    return '%.2f%% 均%.2f 净%+d 每期%+.2f'%(100*hit/len(recs),sz/len(recs),net,net/len(recs))
S300=cr_shrunk(300)
for k in (4,5):
    print('段%d 原CR   :'%k, run2(k, CR))
    print('段%d 收缩300:'%k, run2(k, S300))
