import json
exec(open('gen224.py').read().split("def calc(v)")[0])

def pick_k(pos, g, gw, k):
    if pos<=3 and g>=3 and gw<=4: return [0,1,8,9],[0,1,8,9],['S']
    if pos>=5:
        base=list(ns['POSPOOL'][pos])
        order=sorted(range(10), key=lambda i:-R[g][i])
        rest=[s for s in order if s not in base]
        while len(base)<k and rest: base.append(rest.pop(0))
        return base,base,['P']
    base=list(PJ[pos]); order=sorted(range(10), key=lambda i:-R[g][i])
    low=min(base,key=lambda i:R[g][i]); out=[s for s in order if s not in base]
    if out: base=[out[0] if i==low else i for i in base]
    rest=[s for s in order if s not in base]
    while len(base)<k and rest: base.append(rest.pop(0))
    return base,base,[]

def run_k(k):
    hit=net=0;cur_s=0;sz=0;h13=n13=hr=nr=0
    for r in recs:
        bs,sel,_=pick_k(r['pos'], r['hs']//10, r['hs']%10, k)
        pool=trim(r['pos'],codes(sel))
        cd=sorted(sorted(pool,key=lambda c:-CR[r['pos']][c])[:11]+
                  sorted([c for c in range(1,50) if c not in pool],key=lambda c:-CR[r['pos']][c])[:2])
        if cur_s>=2: cd=rescue_v(r, pool, 3+cur_s)
        h=r['a'] in cd; net+=(47-len(cd)) if h else -len(cd); hit+=h; sz+=len(cd)
        if len(cd)<=13: n13+=1; h13+=h
        else: nr+=1; hr+=h
        cur_s=0 if h else cur_s+1
    return '%.2f%% 均%.2f 净%+d 每期%+.2f | 13档 %.1f%%(%d) 救援 %.1f%%(%d)'%(
        100*hit/len(recs), sz/len(recs), net, net/len(recs), 100*h13/n13, n13, 100*hr/max(1,nr), nr)
for k in (3,4,5,6,7):
    print('%d段(%2d码池): %s'%(k,k*5,run_k(k)))
