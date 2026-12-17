import json
from bisect import bisect_left
from collections import defaultdict,Counter
from datetime import datetime
from zhdate import ZhDate
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
SEG=[(1,5),(6,9),(10,14),(15,19),(20,24),(25,29),(30,34),(35,39),(40,44),(45,49)]
def si(c):
    for i,(s,e) in enumerate(SEG):
        if s<=c<=e: return i
    return 9
def lunar(d):
    try:
        z=ZhDate.from_datetime(datetime(*map(int,d.split('-'))))
        return z.lunar_month,z.lunar_day
    except Exception: return 1,1
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]
    for j in range(lo,hi):
        r=ao[j]; m,dd=lunar(r['date'])
        rows.append(dict(d=r['date'],a=r['sp'],pos=min(j-lo+1,6),hs=h['sp'],sg=si(r['sp']),lm=m,ld=dd))
N=len(rows);cut=int(N*.6)
SIG={'农历日':lambda r:r['ld'],'农历日mod5':lambda r:r['ld']%5,'农历日mod10':lambda r:r['ld']%10,
     '农历日半':lambda r:0 if r['ld']<=15 else 1,'农历日×位置':lambda r:(r['ld'],r['pos']),
     '农历月×日':lambda r:(r['lm'],r['ld']%5),'农历日大小+公历日大小':lambda r:(r['ld']>15,int(r['d'][-2:])>15)}
for n,f in SIG.items():
    tab=defaultdict(Counter);tv=defaultdict(Counter)
    for k in range(30,N):
        v=f(rows[k]); (tab if k<cut else tv)[v][rows[k]['sg']]+=1
    good=tot=grp=0
    for v,c in tab.items():
        if c.total()<25 or tv[v].total()<10: continue
        cold=min(range(10),key=lambda s:c[s])
        good+=tv[v].total()-tv[v][cold]; tot+=tv[v].total(); grp+=1
    print('%-22s 格%3d 覆盖%4d 排除%.2f%%'%(n,grp,tot,100.0*good/tot if tot else 0))
