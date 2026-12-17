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
        L1=cs(y,S,T,meth,heads); L2=L1|cs(y,O[0],O[1],'∩',None)
        L3=L2|cs(y,S,T,'∪',None); L4=L3|cs(y,O[0],O[1],'∪',None)
        C[(y,g,0)]=L1;C[(y,g,1)]=L2;C[(y,g,2)]=L3;C[(y,g,3)]=L4
NEW={'0369/0369':(3,(0,4)),'0369/147':(3,(0,2,3,4)),'0369/258':(1,(0,4)),
     '147/0369':(1,(0,1,2,3,4)),'147/147':(3,(0,4)),'258/0369':(1,(0,1,2,3,4)),
     '258/258':(2,(0,2,4))}
out=[]
for r in rows:
    g=r['g']; y=int(r['d'][:4]); li,hs=NEW[g]
    u=set([x for x in C[(y,g,li)] if hd(x) in hs]); k=len(u)
    hit=1 if r['sp'] in u else 0
    out.append(dict(d=r['d'],p=r['p'],g=g,L=li+1,k=k,c=sorted(u),sp=r['sp'],hit=hit,npt=47*hit-k))
n=len(out);h=sum(x['hit'] for x in out);t=sum(x['k'] for x in out);net=sum(x['npt'] for x in out)
rs=[];cur=0
for x in out:
    if x['hit']==0: cur+=1
    else:
        if cur: rs.append(cur); cur=0
if cur: rs.append(cur)
print('合计 %d期 命中%.2f%% 均%.2f码 净赚%+.2f注/期 EV%+.1f%% 最长连错%d'%(n,h*100.0/n,t*1.0/n,net*1.0/n,net*100.0/t,max(rs)))
yy=defaultdict(lambda:[0,0,0,0])
for x in out:
    a=yy[x['d'][:4]];a[0]+=1;a[1]+=x['hit'];a[2]+=x['k'];a[3]+=x['npt']
print('--- 分年 ---')
for i,y in enumerate(sorted(yy)):
    a=yy[y]; npt=a[3]*1.0/a[0]
    print('  %s: %3d期 命中%.2f%% 均%.1f码 净赚%+.2f注/期 %s'%(y,a[0],a[1]*100.0/a[0],a[2]*1.0/a[0],npt,'✓' if npt>0 else '✗负'))
print('--- 分格 ---')
gg=defaultdict(lambda:[0,0,0,0])
for x in out:
    a=gg[x['g']];a[0]+=1;a[1]+=x['hit'];a[2]+=x['k'];a[3]+=x['npt']
for g in sorted(gg,key=lambda z:-gg[z][3]/gg[z][0]):
    a=gg[g]
    print('  %-9s %3d期 均%4.1f码 命中%6.2f%% 净赚%+.2f注/期  未中%d期'%(g,a[0],a[2]*1.0/a[0],a[1]*100.0/a[0],a[3]*1.0/a[0],a[0]-a[1]))
print('--- 连错分布 ---')
ds=defaultdict(int)
for v in rs: ds[v]+=1
print('  '+' '.join('%d期:%d次'%(k,ds[k]) for k in sorted(ds)))
json.dump(out,open('g2_rows.json','w'),ensure_ascii=False)
