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
def L2full(y,g):
    S,T=g.split('/'); O=OPP[g].split('/')
    return cs(y,S,T,METH[g],None)|cs(y,O[0],O[1],'∩')
G=defaultdict(lambda:[0,0,0,0,0])
for r in rows:
    y=int(r['hkd'][:4]); g=r['g']; u=L2full(y,g); k=len(u)
    a=G[g]; a[0]+=1; a[1]+= (1 if r['sp'] in u else 0); a[2]+=k; a[3]+= 47*(1 if r['sp'] in u else 0)-k
print('=== 单格 L2全头 ===')
info=[]
for g,a in G.items():
    n,a1,k,net=a[0],a[1],a[2],a[3]
    info.append((a1*1.0/n,g,n,k*1.0/n,a1,a1*100.0/n,net*1.0/n))
info.sort(reverse=True)
for x in info:
    print('  %-9s %4d期 均%4.1f码 命中%6.2f%% 净赚%+6.2f/期'%(x[1],x[2],x[3],x[5],x[6]))
print()
print('=== 择时组合（只买命中率最高的前 N 格）===')
acc=[0,0,0,0]
for i,x in enumerate(info):
    acc[0]+=x[2]; acc[1]+=x[4]; acc[2]+=x[2]*x[3]; acc[3]+=x[2]*x[6]
    n=acc[0]
    print('  前%d格 %4d期 月均%4.1f期 均%4.1f码 命中%6.2f%% 月错%4.1f期 净赚%+6.2f/期'%(
        i+1,n,n/82.0,acc[2]/n,acc[1]*100.0/n,(n-acc[1])/82.0,acc[3]/n))
print()
print('=== 反向：只买命中率最低的格（做空思路，不可行，仅供参考）===')
acc=[0,0,0,0]
for x in info[::-1]:
    acc[0]+=x[2]; acc[1]+=x[4]; acc[2]+=x[2]*x[3]; acc[3]+=x[2]*x[6]
    n=acc[0]
    print('  末%d格 %4d期 命中%6.2f%% 净赚%+6.2f/期'%(info.index(x)+0,acc[1]*100.0/n,acc[3]/n))
