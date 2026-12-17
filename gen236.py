import json
exec(open('gen228.py').read().split("if __name__")[0])

def segs_k(r, k, force={1,2,3}):
    pos=r['pos']; g=r['hs']//10; gw=r['hs']%10
    if pos<=3 and g>=3 and gw<=4: base=[0,1,8,9]
    elif pos>=5: base=list(ns['POSPOOL'][pos])
    else: base=list(PJ[pos])
    if pos>=5 or (pos<=3 and g>=3 and gw<=4): return base
    order=sorted(range(10), key=lambda i:-R[g][i])
    cur=list(base)
    # 现有机制：强制换最冷，得到 4 段
    low=min(cur,key=lambda i:R[g][i]); out=[s for s in order if s not in base]
    if out: cur=[out[0] if i==low else i for i in cur]
    # 再加到 k 段：从段外热段依次补
    rest=[s for s in order if s not in cur]
    while len(cur)<k and rest: cur.append(rest.pop(0))
    while len(cur)>k: cur.pop()
    return cur

def run_n(segk, total):
    hit=net=0; cur_s=0; sz=0
    for r in recs:
        sel=segs_k(r, segk)
        pool=trim(r['pos'],codes(sel))
        keep=max(1,total-2)
        cd=sorted(sorted(pool,key=lambda c:-CR[r['pos']][c])[:keep]+
                  sorted([c for c in range(1,50) if c not in pool],key=lambda c:-CR[r['pos']][c])[:total-keep])
        if cur_s>=2: cd=rescue_v(r, pool, 3+cur_s)
        h=r['a'] in cd; net+=(47-len(cd)) if h else -len(cd); hit+=h; sz+=len(cd)
        cur_s=0 if h else cur_s+1
    return '%.2f%% 均码%.2f 净%+d 每期%+.2f'%(100*hit/len(recs),sz/len(recs),net,net/len(recs))

print('段数扫描（总13码）:')
for k in (2,3,4,5,6):
    print('  %d段(%d码池): %s'%(k,k*5,run_n(k,13)))
print('码数扫描（4段池20码）:')
for t in (6,8,10,11,12,13,15,20):
    print('  共%d码: %s'%(t,run_n(4,t)))
