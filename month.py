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
CFG={'147/147':('∩',(0,4),'0369/0369'),'258/258':('∩',(0,4),'0369/0369'),
 '0369/0369':('∩',(0,4),'147/147'),'147/0369':('∪',(0,4),'258/147'),
 '258/0369':('∪',(2,3),'258/147'),'0369/258':('∪',(0,4),'147/0369'),
 '0369/147':('∪',(0,4),'258/258')}
C={}
for g,(meth,heads,opp) in CFG.items():
    S,T=g.split('/');O=opp.split('/')
    for y in range(2020,2027):
        L1=cs(y,S,T,meth,heads);L2=L1|cs(y,O[0],O[1],'∩',None)
        L3=L2|cs(y,S,T,'∪',None);L4=L3|cs(y,O[0],O[1],'∪',None)
        C[(y,g,0)]=L1;C[(y,g,1)]=L2;C[(y,g,2)]=L3;C[(y,g,3)]=L4
ALL=(0,1,2,3,4)
SCHEMES={
 'A 少错档': {g:(3,ALL) for g in CFG},
 'B 当前档': {'0369/0369':(3,(0,4)),'0369/147':(3,(0,2,3,4)),'0369/258':(1,(0,4)),
             '147/0369':(1,ALL),'147/147':(3,(0,4)),'258/0369':(1,ALL),'258/258':(2,(0,2,4))},
 'C 中档(去1头)': {g:(3,(0,2,3,4)) for g in CFG},
 'D 极简档': {'0369/0369':(1,(0,4)),'0369/147':(1,(0,4)),'0369/258':(0,(0,4)),
             '147/0369':(1,(0,4)),'147/147':(1,(0,4)),'258/0369':(1,(0,4)),'258/258':(1,(0,4))},
}
for nm,SC in SCHEMES.items():
    out=[]
    for r in rows:
        g=r['g'];y=int(r['d'][:4]);li,hs=SC[g]
        u=set([x for x in C[(y,g,li)] if hd(x) in hs]);k=len(u)
        hit=1 if r['sp'] in u else 0
        out.append((r['d'],hit,k))
    n=len(out);h=sum(x[1] for x in out);t=sum(x[2] for x in out);net=sum(47*x[1]-x[2] for x in out)
    mm=defaultdict(lambda:[0,0,0])
    for d,hh,k in out:
        a=mm[d[:7]];a[0]+=1;a[1]+=hh;a[2]+=k
    full=[(a[0],a[0]-a[1],47*a[1]-a[2]) for a in mm.values() if a[0]>=10]
    print('=== %s ==='%nm)
    print('  总：%d期 命中%.2f%% 均%.1f码 净赚%+.2f注/期 EV%+.1f%%'%(n,h*100.0/n,t*1.0/n,net*1.0/n,net*100.0/t))
    md=sorted(x[1] for x in full)
    print('  完整月(%d个)：月错期中位%d 均值%.1f 最差%d | 月净赚中位%+.0f 均值%+.0f 最差%+.0f'%(
        len(md),md[len(md)//2],sum(md)/len(md),max(md),
        sorted(x[2] for x in full)[len(full)//2],sum(x[2] for x in full)/len(full),min(x[2] for x in full)))
    dist=defaultdict(int)
    for x in full: dist[x[1]]+=1
    print('  月错期数分布：'+' '.join('错%d期:%d月'%(k,dist[k]) for k in sorted(dist)))
    print()
