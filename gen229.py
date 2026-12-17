import json
from collections import Counter, defaultdict
exec(open('gen224.py').read().split("def calc(v)")[0])
import math
N=len(recs)
hit=0; width=0; by_head=defaultdict(lambda:[0,0]); by_pos=defaultdict(lambda:[0,0])
for r in recs:
    hs=r['hs']; a=hs//10; b=hs%10
    s=a+b; p=a*b; lo,hi=min(s,p),max(s,p)
    w=hi-lo+1; width+=w
    ok = lo<=r['a']<=hi
    hit+=ok
    by_head[a][0]+=ok; by_head[a][1]+=1
    by_pos[r['pos']][0]+=ok; by_pos[r['pos']][1]+=1
exp=width/N/49
print('区间法: 覆盖 %d/%d = %.2f%% | 平均宽度 %.2f → 随机期望 %.2f%% | 差 %+.2f 点'%(hit,N,100*hit/N,width/N,100*exp,100*hit/N-100*exp))
se=math.sqrt(exp*(1-exp)/N); print('z = %+.2f'%((hit/N-exp)/se))
for a in range(5): 
    v=by_head[a]
    if v[1]: print('  头%d: %.2f%% (%d期)'%(a,100*v[0]/v[1],v[1]))
for p in range(1,7):
    v=by_pos[p]; print('  pos%d: %.2f%% (%d期)'%(p,100*v[0]/v[1],v[1]))
# 用户举例
for d in ('2026-12-12','2026-12-13','2026-12-14','2026-12-03','2026-12-08'):
    r=[x for x in recs if x['d']==d]
    if not r: continue
    r=r[0]; hs=r['hs']; a=hs//10; b=hs%10; s=a+b; p=a*b
    print('%s 期%d pos%d 港特%d → %d+%d=%d, %d×%d=%d 区间[%d,%d] 实开%02d %s'%(
        d,r['p'],r['pos'],hs,a,b,s,a,b,p,min(s,p),max(s,p),r['a'],'✓' if min(s,p)<=r['a']<=max(s,p) else '✗'))
