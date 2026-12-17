import json
from bisect import bisect_left
from collections import Counter,defaultdict
exec(open('daily_pick.py').read().split("# ---------- 全量回测")[0])
CRS=defaultdict(lambda:[0]*10);CNT=defaultdict(int)
for r in rows[:cut]:
    CRS[r['pos']][r['sg']]+=1; CNT[r['pos']]+=1
def topk(r,K,use_hk=True):
    pos=r['pos']; tab=CRS[pos]; n=CNT[pos]
    if n<20: return set(cd(POSPOOL[pos]))
    order=sorted(range(10),key=lambda s:-tab[s])[:K]
    if use_hk:
        gh=r['hs']//10; t=max(range(10),key=lambda s:R[gh][s])
        if t not in order: order=order[:-1]+[t]
    return set(sum([list(range(SEG[s][0],SEG[s][1]+1)) for s in order],[]))
def allpool(r): return set(range(1,50))
def run(label,bfn,keep=13,rescue_on=True):
    strk=0;hits=[];amt=0;ok=0;cur=0;mx=0;c6=0
    for r in rows:
        p=bfn(r)
        cd=sorted(p,key=lambda c:-CR[r['pos']][c])[:keep]
        if rescue_on and strk>=3: cd=rescue(r,cd)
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
    print('%-30s 命中%.2f%% 均码%.2f 净%+d 月净%+.0f 赚月%d 最长%d ≥6:%d'%(
        label,100.0*ok/n,amt/n,ok*47-amt,sum(nets)/len(nets),sum(1 for x in nets if x>0),mx,c6))
run('基线+救援',lambda r:set(base13(r)),keep=13)
for K in (6,8):
    run('top%d剪13+救援'%K,lambda r,K=K:topk(r,K,True))
run('全49码剪13+救援',allpool)
run('全49码剪13(无救援)',allpool,rescue_on=False)
