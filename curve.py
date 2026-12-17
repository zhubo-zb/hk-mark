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
def cs(y,S,T,meth,heads=None):
    xs=set([n for n in range(1,50) if rx(n,y)==S])
    ts=set([n for n in range(1,50) if rt(n)==T])
    u=xs&ts if meth=='∩' else xs|ts
    if heads: u=set([x for x in u if hd(x) in heads])
    return u
METH={'147/147':'∩','258/258':'∩','0369/0369':'∩','147/258':'∩','258/147':'∩',
 '147/0369':'∪','258/0369':'∪','0369/258':'∪','0369/147':'∪'}
OPP={'147/147':'0369/0369','258/258':'0369/0369','0369/0369':'147/147','147/0369':'258/147',
 '258/0369':'258/147','0369/258':'147/0369','0369/147':'258/258','147/258':'258/147','258/147':'147/258'}
HS={'0+4':(0,4),'0+2+4':(0,2,4),'0+2+3+4':(0,2,3,4),'全':(0,1,2,3,4)}
TIERS=[('L1','0+4'),('L1','0+2+4'),('L2','0+4'),('L1','0+2+3+4'),('L2','0+2+4'),('L3','0+4'),('L2','0+2+3+4'),('L4','0+4'),('L3','全'),('L4','全')]
def build(y,g,li,hs):
    S,T=g.split('/'); m=METH[g]; O=OPP[g].split('/')
    u=set(cs(y,S,T,m,hs))
    if li>=2: u|=cs(y,O[0],O[1],'∩')
    if li>=3: u|=cs(y,S,T,'∪')
    if li>=4: u|=cs(y,O[0],O[1],'∪')
    return u
print('档位              码数  命中率  月错中位 月错最差 净赚/期')
for li_nm,hs in TIERS:
    li=int(li_nm[1])
    n=0;h=0;t=0;net=0
    mm=defaultdict(lambda:[0,0,0])
    for r in rows:
        y=int(r['hkd'][:4]); u=build(y,r['g'],li,HS[hs]); k=len(u)
        if k==0: continue
        hit=1 if r['sp'] in u else 0
        n+=1;h+=hit;t+=k;net+=47*hit-k
        a=mm[r['d'][:7]];a[0]+=1;a[1]+=hit;a[2]+=k
    miss=sorted(a[0]-a[1] for a in mm.values() if a[0]>=10)
    print('%-14s %5.1f %6.2f%% %8d %8d   %+6.2f'%(li_nm+' '+hs,t*1.0/n,h*100.0/n,miss[len(miss)//2],max(miss),net*1.0/n))
