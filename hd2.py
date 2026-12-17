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
def cs(y,S,T,meth): return {n for n in range(1,50) if (rx(n,y)==S) and (rt(n)==T)} if meth=='∩' else {n for n in range(1,50) if rx(n,y)==S or rt(n)==T}
METH={'147/147':'∩','258/258':'∩','0369/0369':'∩','147/258':'∩','258/147':'∩',
 '147/0369':'∪','258/0369':'∪','0369/258':'∪','0369/147':'∪'}
OPP={'147/147':'0369/0369','258/258':'0369/0369','0369/0369':'147/147','147/0369':'258/147',
 '258/0369':'258/147','0369/258':'147/0369','0369/147':'258/258','147/258':'258/147','258/147':'147/258'}
HS=[('0+4',(0,4)),('0+2+4',(0,2,4)),('0+2+3+4',(0,2,3,4)),('全',(0,1,2,3,4))]
C={}
for g in OPP:
    S,T=g.split('/'); O=OPP[g].split('/')
    for y in range(1990,2028):
        L1=cs(y,S,T,METH[g]); L2=L1|cs(y,O[0],O[1],'∩')
        L3=L2|cs(y,S,T,'∪'); L4=L3|cs(y,O[0],O[1],'∪')
        C[(y,g,0)]=L1;C[(y,g,1)]=L2;C[(y,g,2)]=L3;C[(y,g,3)]=L4
print('格         层 头集      码  命中    净赚/期  EV')
BEST_ACC={}; BEST_NET={}
for g in sorted(OPP,key=lambda x:-sum(1 for r in rows if r['g']==x)):
    xs=[r for r in rows if r['g']==g]
    ba=(-1,None); bn=(-99,None)
    for li in range(4):
        for nm,hs in HS:
            n=0;h=0;t=0;net=0
            for r in xs:
                y=int(r['hkd'][:4]); u={x for x in C[(y,g,li)] if hd(x) in hs}; k=len(u)
                if k==0: continue
                hit=1 if r['sp'] in u else 0
                n+=1;h+=hit;t+=k;net+=47*hit-k
            if n<len(xs)*0.85: continue
            p=h*100.0/n; kk=t*1.0/n; npt=net*1.0/n; ev=net*100.0/t
            if p>ba[0]: ba=(p,(li+1,nm,kk,npt,ev))
            if npt>bn[0]: bn=(npt,(li+1,nm,kk,p,ev))
            print('%-9s L%d %-9s %4.1f %6.2f%% %+7.2f %+6.1f%%'%(g,li+1,nm,kk,p,npt,ev))
    BEST_ACC[g]=(ba[0],)+ba[1]
    BEST_NET[g]=bn[1]
    print('  → 命中最高 L%d %s %0.1f码 %.2f%%'%(ba[1][0],ba[1][1],ba[1][2],ba[0]))
    print()
print('=== 组合：每格取命中最高 ===')
n=0;h=0;t=0;net=0
for r in rows:
    g=r['g']; y=int(r['hkd'][:4]); li,hs=best_a=BEST_ACC[g][0],BEST_ACC[g][1]
    u={x for x in C[(y,g,li-1)] if hd(x) in dict(HS)[hs]}; k=len(u)
    hit=1 if r['sp'] in u else 0
    n+=1;h+=hit;t+=k;net+=47*hit-k
print('  %d期 命中%.2f%% 均%.1f码 净赚%+.2f/期 EV%+.1f%%'%(n,h*100.0/n,t*1.0/n,net*1.0/n,net*100.0/t))
