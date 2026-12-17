import json
from bisect import bisect_left
from collections import Counter,defaultdict
exec(open('daily_pick.py').read().split("# ---------- 全量回测")[0])
def mixcd(r,nmain,ncross):
    pool=sorted(base13(r))
    cd=sorted(pool,key=lambda c:-CR[r['pos']][c])[:nmain]
    out=sorted([c for c in range(1,50) if c not in pool],key=lambda c:-CR[r['pos']][c])
    return sorted(cd+out[:ncross])
def seq_of(fn):
    strk=0;out=[]
    for r in rows:
        cd=fn(r,strk)
        hit=r['a'] in cd
        out.append((hit,len(cd),r['d']))
        strk=strk+1 if not hit else 0
    return out
def ev(ss,label):
    hh=sum(1 for s in ss if s[0]);cc=sum(s[1] for s in ss)
    m=defaultdict(lambda:[0,0])
    for h,c,dd in ss:
        m[dd[:7]][1]+=c
        if h: m[dd[:7]][0]+=1
    nets=[v[0]*47-v[1] for v in m.values()]
    print('  %s 命中%.2f%% 每期%+.2f 赚月%d/%d 月净%+.0f'%(label,100.0*hh/len(ss),(hh*47-cc)/len(ss),sum(1 for x in nets if x>0),len(nets),sum(nets)/len(nets)))
for lab,fn in (('基线+救援',lambda r,s:base13(r)),
               ('11+2跨·连错回基线救援',lambda r,s:mixcd(r,11,2) if s<3 else rescue(r,base13(r)))):
    S=seq_of(fn)
    print(lab)
    ev(S,'全量'); ev(S[:cut],'训练60%'); ev(S[cut:],'验证40%')
