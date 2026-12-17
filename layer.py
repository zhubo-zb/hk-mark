import json
from collections import defaultdict
rows=json.load(open('stat_rows.json'))
rows.sort(key=lambda r:(r['d'],int(r['p'])))
Z26=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def zoff(y): return ((2026-y)%12+12)%12
def zodiac(n,y): return Z26[(n-1+zoff(y))%12]
ROAD={}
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
YRS=range(2020,2027)
C={}
for g,(meth,heads,opp) in CFG.items():
    S,T=g.split('/'); O=opp.split('/')
    for y in YRS:
        L1=cs(y,S,T,meth,heads)
        L2=L1|cs(y,O[0],O[1],'∩',None)
        L3=L2|cs(y,S,T,'∪',None)
        L4=L3|cs(y,O[0],O[1],'∪',None)
        C[(y,g,0)]=L1; C[(y,g,1)]=L2; C[(y,g,2)]=L3; C[(y,g,3)]=L4
print('=== 逐格分阶段加码 (L1原码 | L2补对面∩ | L3本格∪ | L4对面∪) ===')
print('  格         层 码数  命中    保本   净赚/期')
BEST={}
for g in sorted(CFG,key=lambda x:-sum(1 for r in rows if r['g']==x)):
    xs=[r for r in rows if r['g']==g]
    if not xs: continue
    bl=-99;bli=0
    for li in range(4):
        n=0;h=0;t=0;net=0
        for r in xs:
            y=int(r['d'][:4]); u=C[(y,g,li)]; k=len(u)
            if k==0: continue
            n+=1; hit=1 if r['sp'] in u else 0
            h+=hit; t+=k; net+=47*hit-k
        npt=net*1.0/n
        print('  %-9s L%d %4.1f %6.2f%% %5.1f%% %+6.2f'%(g,li+1,t*1.0/n,h*100.0/n,t*1.0/n/47*100,npt))
        if npt>bl: bl=npt; bli=li
    BEST[g]=bli
    print('  → 选 L%d，%+.2f 注/期'%(bli+1,bl))
    print()
out=[]
for r in rows:
    g=r['g']; y=int(r['d'][:4]); li=BEST[g]
    u=C[(y,g,li)]
    out.append((r['d'],1 if r['sp'] in u else 0,len(u)))
n=len(out);h=sum(x[1] for x in out);t=sum(x[2] for x in out);net=sum(47*x[1]-x[2] for x in out)
rs=[];cur=0
for x in out:
    if x[1]==0: cur+=1
    else:
        if cur: rs.append(cur); cur=0
if cur: rs.append(cur)
print('=== 全格最优层合计 ===')
print('  %d期 命中%.2f%% 均%.2f码 净赚%+.2f注/期 EV%+.1f%% 最长连错%d'%(n,h*100.0/n,t*1.0/n,net*1.0/n,net*100.0/t,max(rs)))
yy=defaultdict(lambda:[0,0,0,0])
for d,h_,k_ in out:
    y=d[:4]; yy[y][0]+=1; yy[y][1]+=h_; yy[y][2]+=k_; yy[y][3]+=47*h_-k_
for y in sorted(yy):
    a,b,c,e=yy[y]
    print('  %s: %3d期 命中%.2f%% 均%.1f码 净赚%+.2f'%(y,a,b*100.0/a,c*1.0/a,e/a))
