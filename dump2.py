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
BEST={'0369/0369':1,'147/0369':1,'258/258':1,'147/147':2,'0369/258':0,'258/0369':1,'0369/147':0}
C={}
for g,(meth,heads,opp) in CFG.items():
    S,T=g.split('/'); O=opp.split('/')
    for y in range(2020,2027):
        L1=cs(y,S,T,meth,heads)
        L2=L1|cs(y,O[0],O[1],'∩',None)
        L3=L2|cs(y,S,T,'∪',None)
        L4=L3|cs(y,O[0],O[1],'∪',None)
        C[(y,g,0)]=sorted(L1); C[(y,g,1)]=sorted(L2); C[(y,g,2)]=sorted(L3); C[(y,g,3)]=sorted(L4)
recs=[]
for r in rows:
    g=r['g']; y=int(r['d'][:4]); li=BEST[g]; c=C[(y,g,li)]; k=len(c)
    hit=1 if r['sp'] in c else 0
    recs.append(dict(d=r['d'],p=r['p'],g=g,L=li+1,k=k,c=c,sp=r['sp'],hit=hit,npt=47*hit-k))
recs.sort(key=lambda x:(x['d'],int(x['p'])),reverse=True)
n=len(recs);h=sum(x['hit'] for x in recs);t=sum(x['k'] for x in recs);net=sum(x['npt'] for x in recs)
rs=[];cur=0
for x in recs[::-1]:
    if x['hit']==0: cur+=1
    else:
        if cur: rs.append(cur); cur=0
if cur: rs.append(cur)
yearly={}
for x in recs:
    y=x['d'][:4]; a=yearly.setdefault(y,[0,0,0,0]); a[0]+=1;a[1]+=x['hit'];a[2]+=x['k'];a[3]+=x['npt']
grid={}
for x in recs:
    g=x['g']; a=grid.setdefault(g,[0,0,0,0,x['k']]); a[0]+=1;a[1]+=x['hit'];a[2]+=x['k'];a[3]+=x['npt']
summ=dict(n=n,hit=h,rate=round(h*100.0/n,2),k=t,codes=round(t*1.0/n,2),
          net=round(net*1.0/n,2),ev=round(net*100.0/t,2),maxstreak=max(rs))
yr={y:dict(n=a[0],hit=a[1],rate=round(a[1]*100.0/a[0],2),codes=round(a[2]*1.0/a[0],2),
           net=round(a[3]*1.0/a[0],2)) for y,a in sorted(yearly.items())}
gd={g:dict(n=a[0],hit=a[1],rate=round(a[1]*100.0/a[0],2),codes=round(a[2]*1.0/a[0],2),
           net=round(a[3]*1.0/a[0],2),L=BEST[g]+1) for g,a in sorted(grid.items(),key=lambda z:-z[1][3])}
out=dict(summ=summ,yearly=yr,grid=gd,recs=recs)
json.dump(out,open('fgrid.json','w'),ensure_ascii=False,default=int)
print(json.dumps(summ,ensure_ascii=False))
print(json.dumps(gd,ensure_ascii=False))
