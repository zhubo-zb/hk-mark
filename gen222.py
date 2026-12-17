import json
from collections import Counter
exec(open('gen221.py').read().split("print('总体'")[0])

src_c=Counter()
for x in R_:
    if not x['hit']: continue
    r=x['r']
    src_c['池内' if r['a'] in x['pool'] else '跨段补码']+=1
print('命中来源:',dict(src_c))

# 变体A：13 全从段内取（CR 前 13），不收跨段补码
def base13_inside(r,v='swap'):
    bs,sel,_=pick_v(r['pos'], r['hs']//10, r['hs']%10, v)
    pool=sorted(codes(sel))
    return sorted(sorted(pool,key=lambda c:-CR[r['pos']][c])[:13])

def out13_inside(r,v='swap'):
    return base13_inside(r,v)

# 变体B：pos1 用 R[g] 前4段（动态底座），其余不变
def pick_dyn(pos,g,gw):
    if pos<=3 and g>=3 and gw<=4: return [0,1,8,9],[0,1,8,9],['SPECIAL']
    if pos>=5: return list(ns['POSPOOL'][pos]),list(ns['POSPOOL'][pos]),['POOL']
    base=list(PJ[pos])
    if pos==1:
        new=sorted(range(10),key=lambda i:-R[g][i])[:4]
        return new,new,[]
    low=min(base,key=lambda i:R[g][i]); top1=max(range(10),key=lambda i:R[g][i])
    order=sorted(range(10),key=lambda i:-R[g][i]); out=[s for s in order if s not in base]
    if out: return base,[out[0] if i==low else i for i in base],[[NM[out[0]],NM[low]]]
    return base,base,[]

def runm(pickfn, inside=False):
    hit=net=sz=0;mx=0;cur=0;cur_s=0
    h13=n13=hr=nr=0
    for r in recs:
        bs,sel,_=pickfn(r['pos'],r['hs']//10,r['hs']%10)
        pool=sorted(codes(sel))
        b13=sorted(sorted(pool,key=lambda c:-CR[r['pos']][c])[:13])
        if inside:
            cd=b13
        else:
            cd=sorted(sorted(b13,key=lambda c:-CR[r['pos']][c])[:11]+
                     sorted([c for c in range(1,50) if c not in b13],key=lambda c:-CR[r['pos']][c])[:2])
        if cur_s>=2: cd=rescue_v(r, b13, 3+cur_s)
        h=r['a'] in cd
        net+=(47-len(cd)) if h else -len(cd); sz+=len(cd); hit+=h
        if len(cd)<=13: n13+=1; h13+=h
        else: nr+=1; hr+=h
        cur=0 if h else cur+1; mx=max(mx,cur); cur_s=0 if h else cur_s+1
    return '%.2f%% 均%.2f 净%+d 连错%d | 13档 %.2f(%d) 救援 %.2f(%d)'%(
        100*hit/len(recs), sz/len(recs), net, mx, 100*h13/max(1,n13), n13, 100*hr/max(1,nr), nr)

def pick_swap(pos,g,gw): return pick_v(pos,g,gw,'swap')
print('基准swap     ', runm(pick_swap, False))
print('A 池内13      ', runm(pick_swap, True))
print('B pos1动态top4', runm(pick_dyn, False))
print('A+B          ', runm(pick_dyn, True))
