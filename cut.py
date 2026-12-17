import json, math
from collections import defaultdict
recs=json.load(open('g2_rows.json'))   # B档 1204 条：d p g L k c sp hit npt
ao=json.load(open('ao_draws.json'))
sums={}
for x in ao: sums[(x['date'],x['period'])]=sum(x['nums'])%10
def stat(name,fn):
    n=0;h=0;t=0;net=0
    for r in recs:
        u=fn(r)
        if not u: continue
        k=len(u); n+=1
        hit=1 if r['sp'] in u else 0
        h+=hit; t+=k; net+=47*hit-k
    print('  %-22s %5.1f码 命中%6.2f%% 净赚%+6.2f注/期 EV%+6.1f%%'%(name,t*1.0/n,h*100.0/n,net*1.0/n,net*100.0/t))
print('=== B档 1204期 减法实验 ===')
stat('原样',lambda r:set(r['c']))
stat('杀期号尾',lambda r:set(x for x in r['c'] if x%10!=int(r['p'])%10))
stat('杀和值尾',lambda r:set(x for x in r['c'] if x%10!=sums.get((r['d'],r['p']),-1)))
stat('杀期号尾+和值尾',lambda r:set(x for x in r['c'] if x%10!=int(r['p'])%10 and x%10!=sums.get((r['d'],r['p']),-1)))
def hd(n): return 0 if n<10 else n//10
stat('只留0+4头',lambda r:set(x for x in r['c'] if hd(x) in (0,4)))
stat('只留0+2+4头',lambda r:set(x for x in r['c'] if hd(x) in (0,2,4)))
stat('杀期号尾+只留0/4头',lambda r:set(x for x in r['c'] if x%10!=int(r['p'])%10 and hd(x) in (0,4)))
stat('杀期号尾+留0/2/4头',lambda r:set(x for x in r['c'] if x%10!=int(r['p'])%10 and hd(x) in (0,2,4)))
stat('杀1头',lambda r:set(x for x in r['c'] if hd(x)!=1))
