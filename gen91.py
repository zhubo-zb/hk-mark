import json
from bisect import bisect_left
from collections import Counter,defaultdict
exec(open('daily_pick.py').read().split("# ---------- 全量回测")[0])
# 位置×段 训练命中率
CRS=defaultdict(lambda:[0]*10);CNT=defaultdict(int)
for r in rows[:cut]:
    CRS[r['pos']][r['sg']]+=1; CNT[r['pos']]+=1
def base_alt(r,K,use_hk=True,gap=1):
    pos=r['pos']; tab=CRS[pos]; n=CNT[pos]
    if n<20: return set(cd(POSPOOL[pos]))
    order=sorted(range(10),key=lambda s:-tab[s])
    sel=order[:K]
    if use_hk:
        gh=r['hs']//10
        # 港头最热段（全期 R 表）
        t=max(range(10),key=lambda s:R[gh][s])
        if t not in sel: sel=sel[:-1]+[t]
    return set(sum([list(range(SEG[s][0],SEG[s][1]+1)) for s in sel],[]))
def run(label,bfn,keep=13,raw=False):
    strk=0;hits=[];amt=0;ok=0;cur=0;mx=0;c6=0
    for r in rows:
        p=bfn(r)
        cd=sorted(p) if raw else (sorted(p,key=lambda c:-CR[r['pos']][c])[:keep] if len(p)>keep else sorted(p))
        if strk>=3: cd=rescue(r,cd)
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
    print('%-22s 命中%.2f%% 均码%.2f 净%+d 月净%+.0f 赚月%d 最长%d ≥6:%d'%(
        label,100.0*ok/n,amt/n,ok*47-amt,sum(nets)/len(nets),sum(1 for x in nets if x>0),mx,c6))
print('当前(底座4段+港头插换)')
run('基线',lambda r: base13(r),raw=True)
for K in (3,4,5,6,7,8):
    run('top%d段+港头插'%K,lambda r,K=K:base_alt(r,K,True))
    run('top%d段不插港头'%K,lambda r,K=K:base_alt(r,K,False))
