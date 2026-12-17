import json
from bisect import bisect_left
from collections import Counter,defaultdict
exec(open('daily_pick.py').read().split("# ---------- 全量回测")[0])
def run(TH,KZ,KH,KT=0,KTX=0,CAP=0):
    strk=0;hits=[];amt=0;ok=0
    cur=0;mx=0;c6=0
    for r in rows:
        cd0=base13(r)
        if strk>=TH:
            p=set(cd0)
            keys={'Z':(zhi(r['pa'],r['d']) if r['pa'] else '-',r['pos']),'HK':r['hs'],'TX':(r['hs']//10,r['hs']%10)}
            for kind,K in (('Z',KZ),('HK',KH),('TX',KTX)):
                for s in TOPS[kind].get(keys[kind],[])[:K]:
                    seg=set(range(SEG[s][0],SEG[s][1]+1))
                    if not (seg&p): p|=seg
            cd=sorted(sorted(p,key=lambda c:-CR[r['pos']][c])[:CAP]) if CAP else sorted(p)
        else: cd=cd0
        hit=r['a'] in cd
        hits.append((hit,len(cd),r['d']))
        amt+=len(cd)
        if hit: ok+=1
        strk=strk+1 if not hit else 0
        if not hit:
            cur+=1;mx=max(mx,cur)
        else:
            if cur>=6: c6+=1
            cur=0
    if cur>=6: c6+=1
    n=len(hits)
    m=defaultdict(lambda:[0,0])
    for h,c,dd in hits:
        m[dd[:7]][1]+=c
        if h: m[dd[:7]][0]+=1
    nets=[v[0]*47-v[1] for v in m.values()]
    print('TH%d Z%d H%d cap%d | 命中%.2f%% 均码%.2f 净%+d 月净%+.0f 赚月%d 最长%d ≥6:%d'%(
        TH,KZ,KH,CAP,100.0*ok/n,amt/n,ok*47-amt,sum(nets)/len(nets),sum(1 for x in nets if x>0),mx,c6))

for CAP in (0,16,18,20,22):
    for KZ,KH in ((4,2),(5,2),(6,2),(8,2)):
        run(3,KZ,KH,CAP=CAP)
