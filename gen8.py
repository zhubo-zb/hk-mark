import json
from collections import defaultdict
rows=json.load(open('full_rows.json'))
Z26=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def zoff(y): return ((2026-y)%12+12)%12
def zodiac(n,y): return Z26[(n-1+zoff(y))%12]
def road_z(z,y):
    mn=min(n for n in range(1,50) if zodiac(n,y)==z); t=mn%10
    return '147' if t in (1,4,7) else ('258' if t in (2,5,8) else '0369')
def rx(n,y): return road_z(zodiac(n,y),y)
def rt(n):
    t=n%10
    return '147' if t in (1,4,7) else ('258' if t in (2,5,8) else '0369')
def hd(n): return 0 if n<10 else n//10
def cs(y,S,T,meth):
    xs=set([n for n in range(1,50) if rx(n,y)==S])
    ts=set([n for n in range(1,50) if rt(n)==T])
    return xs&ts if meth=='∩' else xs|ts
OPP={'0369/147':'258/258','147/0369':'258/147','258/0369':'258/147'}
METH={'0369/147':'∪','147/0369':'∪','258/0369':'∪'}
BUY=set(OPP.keys())
def pool(y,g):
    S,T=g.split('/'); O=OPP[g].split('/')
    return sorted(cs(y,S,T,METH[g]) | cs(y,O[0],O[1],'∩'))
recs=[];mm=defaultdict(lambda:[0,0,0])
for r in rows:
    if r['g'] not in BUY: continue
    y=int(r['hkd'][:4]); c=pool(y,r['g']); k=len(c)
    hit=1 if r['sp'] in c else 0
    recs.append(dict(d=r['d'],p=r['p'],g=r['g'],k=k,c=c,sp=r['sp'],hit=hit,npt=47*hit-k))
    a=mm[r['d'][:7]];a[0]+=1;a[1]+=hit;a[2]+=k
recs.sort(key=lambda x:(x['d'],int(x['p'])),reverse=True)
n=len(recs);h=sum(x['hit'] for x in recs);t=sum(x['k'] for x in recs);net=sum(x['npt'] for x in recs)
monthly=[dict(y=k,v=a[0],miss=a[0]-a[1],net=47*a[1]-a[2],bet=a[2],ret=47*a[1]) for k,a in sorted(mm.items()) if a[0]>=3]
S=dict(n=n,rate=round(h*100.0/n,2),codes=round(t*1.0/n,2),net=round(net*1.0/n,2),
       months=len(monthly),per_month=round(n/82.0,1),
       miss_per_month=round((n-h)/82.0,1),hit_per_month=round(h/82.0,1),
       bet_month=round(t/82.0,0),ret_month=round(47*h/82.0,0))
print(json.dumps(S,ensure_ascii=False))
D=dict(summ=S,monthly=monthly,recs=recs)
js=json.dumps(D,ensure_ascii=False,separators=(',',':'))
open('gen8_data.json','w').write(js)
print('json',len(js))
