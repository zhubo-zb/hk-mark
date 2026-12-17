import json
from collections import defaultdict
rows=json.load(open('stat_rows.json'))
rows.sort(key=lambda r:(r['d'],int(r['p'])))
Z26=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def zoff(y): return ((2026-y)%12+12)%12
def zodiac(n,y): return Z26[(n-1+zoff(y))%12]
def road_z(z,y):
    mn=min(n for n in range(1,50) if zodiac(n,y)==z)
    t=mn%10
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
CFG={
 '147/147':  ('∩',(0,4),'0369/0369'),
 '258/258':  ('∩',(0,4),'0369/0369'),
 '0369/0369':('∩',(0,4),'147/147'),
 '147/0369': ('∪',(0,4),'258/147'),
 '258/0369': ('∪',(2,3),'258/147'),
 '0369/258': ('∪',(0,4),'147/0369'),
 '0369/147': ('∪',(0,4),'258/258'),
}
C={}
for g,(meth,heads,opp) in CFG.items():
    S,T=g.split('/'); O=opp.split('/')
    for y in range(2020,2027):
        L1=cs(y,S,T,meth,heads)
        L2=L1|cs(y,O[0],O[1],'∩',None)
        L3=L2|cs(y,S,T,'∪',None)
        L4=L3|cs(y,O[0],O[1],'∪',None)
        C[(y,g,0)]=L1;C[(y,g,1)]=L2;C[(y,g,2)]=L3;C[(y,g,3)]=L4
HS=[('0+4',(0,4)),('0+2+4',(0,2,4)),('0+4+2+3',(0,2,3,4)),('全',(0,1,2,3,4))]
LN=['L1','L2','L3','L4']
print('格        层  头集      码数  命中    净赚/期  每期盈亏')
for g in sorted(CFG):
    xs=[r for r in rows if r['g']==g]
    if not xs: continue
    best=(-99,'')
    for li in range(4):
        for nm,hs in HS:
            n=0;h=0;t=0;net=0
            for r in xs:
                y=int(r['d'][:4]); u=set([x for x in C[(y,g,li)] if hd(x) in hs])
                k=len(u)
                if k==0: continue
                hit=1 if r['sp'] in u else 0
                n+=1;h+=hit;t+=k;net+=47*hit-k
            if n==0: continue
            kk=t*1.0/n; npt=net*1.0/n; p=h*100.0/n
            mark=''
            if npt>best[0]: best=(npt,'%s %s %d码 %.1f%%'%(LN[li],nm,kk,p))
            print('%-9s %s %-9s %5.1f %6.2f%% %+7.2f   %+6.1f%%'%(g,LN[li],nm,kk,p,npt,(net*100.0/t)))
    print('  → 最优：%s'%(best[1]))
    print()
