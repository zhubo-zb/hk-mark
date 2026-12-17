import json
exec(open('gen224.py').read().split("for f in [set()")[0])

def b13(r, force):
    bs,sel,_=pick_f(r['pos'],r['hs']//10,r['hs']%10, force); return trim(r['pos'],codes(sel))

def out_k(r, force, keep, top_cap=None):
    pool=sorted(b13(r,force))
    srt=sorted(pool,key=lambda c:-CR[r['pos']][c])
    if top_cap is None: cd=srt[:keep]
    else:
        cd=[]; cnt={}
        for c in srt:
            h=(c-1)//10
            if cnt.get(h,0)>=top_cap: continue
            cd.append(c); cnt[h]=cnt.get(h,0)+1
            if len(cd)>=keep: break
        if len(cd)<keep: cd=srt[:keep] if False else cd
    out=sorted([c for c in range(1,50) if c not in pool],key=lambda c:-CR[r['pos']][c])
    return sorted(cd+out[:13-keep])

def runk(force, keep, cap=None):
    hit=net=sz=0;cur_s=0;mx=0;h13=n13=hr=nr=0
    for r in recs:
        cd = rescue_v(r, b13(r,force), 3+cur_s) if cur_s>=2 else out_k(r,force,keep,cap)
        h=r['a'] in cd; net+=(47-len(cd)) if h else -len(cd); sz+=len(cd); hit+=h
        if len(cd)<=13: n13+=1; h13+=h
        else: nr+=1; hr+=h
        cur_s=0 if h else cur_s+1
    return '%.2f%% 均%.2f 净%+d | 13档 %.1f%%(%d) 救援 %.1f%%(%d)'%(100*hit/len(recs),sz/len(recs),net,100*h13/n13,n13,100*hr/nr,nr)

F={1,2,3}
print('现在 11+2       ', runk(F,11))
print('12+1            ', runk(F,12))
print('10+3            ', runk(F,10))
print('9+4             ', runk(F,9))
print('8+5             ', runk(F,8))
print('13+0            ', runk(F,13))
print('11+2 每头≤3     ', runk(F,11,3))
print('11+2 每头≤2     ', runk(F,11,2))
