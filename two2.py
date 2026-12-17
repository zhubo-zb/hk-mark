import json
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
NINE=['147/147','147/258','147/0369','258/147','258/258','258/0369','0369/147','0369/258','0369/0369']
OPP=True
for TG in ['147/258','258/147']:
    xs=[r for r in rows if r['g']==TG]
    ys=sorted(set(int(r['hkd'][:4]) for r in xs))
    print('=== %s %d期 ==='%(TG,len(xs)))
    res=[]
    for meth in ['∩','∪']:
        for li in ['L1','L2','L3','L4']:
            for nm,hs in HS:
                if li in ('L2','L4') and not OPP: continue
                for opp in (NINE if li in ('L2','L4') else [None]):
                    if opp==TG: continue
                    n=0;h=0;t=0;net=0
                    for r in xs:
                        y=int(r['hkd'][:4]); S,T=TG.split('/')
                        L1=cs(y,S,T,meth,hs)
                        u=set(L1)
                        if li in ('L2','L3','L4'): u|=cs(y,S,T,'∪',None)
                        if li in ('L2','L4') and opp:
                            O=opp.split('/'); u|=cs(y,O[0],O[1],'∩')
                        if li=='L4' and opp:
                            O=opp.split('/'); u|=cs(y,O[0],O[1],'∪')
                        k=len(u)
                        if k==0: continue
                        hit=1 if r['sp'] in u else 0
                        n+=1;h+=hit;t+=k;net+=47*hit-k
                    if n<len(xs)*0.9: continue
                    res.append((net*1.0/n,net*100.0/t,h*100.0/n,t*1.0/n,meth,li,nm,opp))
    res.sort(reverse=True)
    for x in res[:12]:
        print('  净赚%+6.2f EV%+6.1f%% 命中%5.2f%% %4.1f码  [%s %s %s opp=%s]'%(x[0],x[1],x[2],x[3],x[4],x[5],x[6],x[7]))
    print()
