import json
from collections import defaultdict, Counter
exec(open('gen226.py').read().split("F={1,2,3}")[0])

def out_segcap(r, force, cap):
    pool=sorted(b13(r,force))
    srt=sorted(pool,key=lambda c:-CR[r['pos']][c])
    cd=[]; cnt=defaultdict(int)
    for c in srt:
        s=seg_of(c) if 'seg_of' in dir() else None
        si=0
        for i,(a,b) in enumerate(SEG):
            if a<=c<=b: si=i; break
        if cnt[si]>=cap: continue
        cd.append(c); cnt[si]+=1
        if len(cd)>=11: break
    if len(cd)<11:
        for c in srt:
            if c not in cd: cd.append(c)
            if len(cd)>=11: break
    out=sorted([c for c in range(1,50) if c not in pool],key=lambda c:-CR[r['pos']][c])
    return sorted(cd+out[:2])

def runsc(force,cap):
    hit=net=0;cur_s=0;h13=n13=hr=nr=0
    for r in recs:
        cd = rescue_v(r, b13(r,force), 3+cur_s) if cur_s>=2 else out_segcap(r,force,cap)
        h=r['a'] in cd; net+=(47-len(cd)) if h else -len(cd); hit+=h
        if len(cd)<=13: n13+=1; h13+=h
        else: nr+=1; hr+=h
        cur_s=0 if h else cur_s+1
    return '%.2f%% 净%+d | 13档 %.1f%%'%(100*hit/len(recs),net,100*h13/n13)
F={1,2,3}
for cap in (2,3,4,5):
    print('每段≤%d'%cap, runsc(F,cap))
print('现在11+2', runsc(F,99))

# 段内第j名的命中率（验证排序区分力）
rank_hit=defaultdict(lambda:[0,0])
for r in recs:
    pool=sorted(b13(r,F))
    srt=sorted(pool,key=lambda c:-CR[r['pos']][c])
    for j,c in enumerate(srt[:19],1):
        rank_hit[j][1]+=1
        if c==r['a']: rank_hit[j][0]+=1
print('段内排名j 命中率:', ' '.join('%d:%.1f%%'%(j,100*v[0]/v[1]) for j,v in sorted(rank_hit.items()) if j<=19))
