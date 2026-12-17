import json
exec(open('gen218.py').read().split("VS = ['base'")[0])

def pick_f(pos, g, gw, which, top4=False):
    if pos <= 3 and g >= 3 and gw <= 4:
        return [0,1,8,9],[0,1,8,9],['S']
    if pos >= 5:
        return list(ns['POSPOOL'][pos]),list(ns['POSPOOL'][pos]),['P']
    base = list(PJ[pos])
    order = sorted(range(10), key=lambda i: -R[g][i])
    if pos in which and top4:
        return order[:4], order[:4], []
    if pos in which:
        low = min(base, key=lambda i: R[g][i]); out = [s for s in order if s not in base]
        return base, [out[0] if i == low else i for i in base], []
    low = min(base, key=lambda i: R[g][i]); top1 = order[0]
    if top1 in base: return base, base, []
    return base, [top1 if i == low else i for i in base], []

def b13f(r, fn):   
    bs,sel,_=fn(r['pos'],r['hs']//10,r['hs']%10); return trim(r['pos'],codes(sel))

def o13(r, fn):
    pool=sorted(b13f(r,fn)); cd=sorted(pool,key=lambda c:-CR[r['pos']][c])[:11]
    out=sorted([c for c in range(1,50) if c not in pool],key=lambda c:-CR[r['pos']][c])
    return sorted(cd+out[:2])

def run2(fn):
    hit=net=sz=0;mx=0;cur=0;cur_s=0;h13=n13=hr=nr=0
    for r in rows:
        cd = rescue_v(r, b13f(r,fn), 3+cur_s) if cur_s>=2 else o13(r,fn)
        h = r['a'] in cd
        net += (47-len(cd)) if h else -len(cd); sz+=len(cd); hit+=h
        if len(cd)<=13: n13+=1; h13+=h
        else: nr+=1; hr+=h
        cur = 0 if h else cur+1; mx=max(mx,cur); cur_s = 0 if h else cur_s+1
    return '%.2f%% 均%.2f 净%+d 连错%d | 13档 %.2f%%(%d) 救援 %.2f%%(%d)'%(
        100*hit/len(rows), sz/len(rows), net, mx, 100*h13/max(1,n13), n13, 100*hr/max(1,nr), nr)

def mk(which, top4=False, base_swap=False):
    return lambda p,g,w: pick_f(p,g,w, which | ({1} if base_swap else set()), top4)

print('原版            ', run2(mk(set())))
print('pos1强换        ', run2(mk({1})))
print('p1+p2           ', run2(mk({1,2})))
print('p1..p3          ', run2(mk({1,2,3})))
print('p1..p4全强换    ', run2(mk({1,2,3,4})))
print('p2单            ', run2(mk({2})))
print('p3单            ', run2(mk({3})))
print('p4单            ', run2(mk({4})))
print('p1..p4 + p1top4 ', run2(mk({1,2,3,4}, top4=True)))
