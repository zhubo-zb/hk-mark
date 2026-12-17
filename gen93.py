import json
from bisect import bisect_left
from collections import Counter,defaultdict
exec(open('daily_pick.py').read().split("# ---------- 全量回测")[0])
def mix(nmain,ncross,rescue_on=True):
    def f(r,strk):
        pool=sorted(base13(r))
        cd=sorted(pool,key=lambda c:-CR[r['pos']][c])[:nmain]
        out=sorted([c for c in range(1,50) if c not in pool],key=lambda c:-CR[r['pos']][c])
        cd=sorted(cd+out[:ncross])
        if rescue_on and strk>=3: cd=rescue(r,cd)
        return cd
    return f
def run(label,fn):
    strk=0;hits=[];amt=0;ok=0;cur=0;mx=0;c6=0
    for r in rows:
        cd=fn(r,strk)
        hit=r['a'] in cd
        hits.append((hit,len(cd),r['d'])); amt+=len(cd)
        if hit: ok+=1
        if not hit: cur+=1;mx=max(mx,cur)
        else:
            if cur>=6: c6+=1
            cur=0
        strk=strk+1 if not hit else 0
    if cur>=6: c6+=1
    n=len(hits); m=defaultdict(lambda:[0,0])
    for h,c,dd in hits:
        m[dd[:7]][1]+=c
        if h: m[dd[:7]][0]+=1
    nets=[v[0]*47-v[1] for v in m.values()]
    print('%-26s 命中%.2f%% 均码%.2f 净%+d 月净%+.0f 赚月%d 最长%d ≥6:%d'%(
        label,100.0*ok/n,amt/n,ok*47-amt,sum(nets)/len(nets),sum(1 for x in nets if x>0),mx,c6))
run('基线',lambda r,s:base13(r))
for n in (12,11,10,9,8):
    run('%d主+%d跨'%(n,13-n),mix(n,13-n))
    run('%d主+%d跨(无救援)'%(n,13-n),lambda r,s,n=n:mix(n,13-n,False)(r,s))
