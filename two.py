import json
from collections import defaultdict
rows=json.load(open('full_rows.json'))
Z26=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def zoff(y): return ((2026-y)%12+12)%12
def zodiac(n,y): return Z26[(n-1+zoff(y))%12]
def road_z(z,y):
    mn=min(n for n in range(1,50) if zodiac(n,y)==z); t=mn%10
    return '147' if t in (1,4,7) else ('258' if t in (2,5,8) else '0369')
def road_x(n,y): return road_z(zodiac(n,y),y)
def road_t(n):
    t=n%10
    return '147' if t in (1,4,7) else ('258' if t in (2,5,8) else '0369')
def hd(n): return 0 if n<10 else n//10
def cs(y,S,T,meth,heads=None):
    xs=set([n for n in range(1,50) if road_x(n,y)==S])
    ts=set([n for n in range(1,50) if road_t(n)==T])
    u=xs&ts if meth=='∩' else xs|ts
    if heads: u=set([x for x in u if hd(x) in heads])
    return u
HS=[('0+4',(0,4)),('0+2+4',(0,2,4)),('0+2+3+4',(0,2,3,4)),('全',(0,1,2,3,4))]
for TG in ['147/258','258/147']:
    xs=[r for r in rows if r['g']==TG]
    print('=== %s  %d期 ==='%(TG,len(xs)))
    for meth in ['∩','∪']:
        for nm,hs in HS:
            n=0;h=0;t=0;net=0
            for r in xs:
                y=int(r['hkd'][:4]); S,T=TG.split('/')
                u=cs(y,S,T,meth,hs); k=len(u)
                if k==0: continue
                hit=1 if r['sp'] in u else 0
                n+=1;h+=hit;t+=k;net+=47*hit-k
            print('  %s %-9s 空集'%(meth,nm)) if n==0 else print('  %s %-9s %4.1f码 命中%6.2f%% 净赚%+6.2f EV%+6.1f%%'%(meth,nm,t*1.0/n,h*100.0/n,net*1.0/n,net*100.0/t))
    print()
