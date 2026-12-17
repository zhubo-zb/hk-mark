import json
from collections import Counter, defaultdict
rows=json.load(open('full_rows.json'))
ao=json.load(open('ao_draws.json'))
AO={(x['date'],x['period']):x for x in ao}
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
def cs(y,S,T,meth):
    xs=set([n for n in range(1,50) if rx(n,y)==S])
    ts=set([n for n in range(1,50) if rt(n)==T])
    return xs&ts if meth=='∩' else xs|ts
METH={'147/147':'∩','258/258':'∩','0369/0369':'∩','147/258':'∩','258/147':'∩',
 '147/0369':'∪','258/0369':'∪','0369/258':'∪','0369/147':'∪'}
OPP={'147/147':'0369/0369','258/258':'0369/0369','0369/0369':'147/147','147/0369':'258/147',
 '258/0369':'258/147','0369/258':'147/0369','0369/147':'258/258','147/258':'258/147','258/147':'147/258'}
ALL=list(range(1,50))
# 遗漏
miss={}
for i,r in enumerate(rows):
    pass
last={}
MISS=[0]*len(rows)
for i,r in enumerate(rows):
    s=r['sp']; MISS[i]=i-last.get(s,0); last[s]=i
# 近5期热度
HOT=[0]*len(rows)
for i,r in enumerate(rows):
    c=Counter()
    for j in range(max(0,i-5),i): c[rows[j]['sp']]+=1
    HOT[i]=c
recs=[]
for i,r in enumerate(rows):
    y=int(r['hkd'][:4]); g=r['g']; S,T=g.split('/'); O=OPP[g].split('/')
    L1=cs(y,S,T,METH[g]); L2=cs(y,O[0],O[1],'∩'); L3=cs(y,S,T,'∪'); L4=cs(y,O[0],O[1],'∪')
    a=AO.get((r['d'],r['p'],))
    ft=set(x%10 for x in a['nums']) if a else set()
    sc={}
    for n in ALL:
        s=0.0
        if n in L1: s+=5
        elif n in L2: s+=3.5
        elif n in L3: s+=2.2
        elif n in L4: s+=1.4
        else: s+=0.2
        if hd(n) in (0,4): s+=1.1
        if n%10 in ft: s+=0.7
        if rx(n,y)==rx(r['hksp'],int(r['hkd'][:4])) or rt(n)==rt(r['hksp']): s+=0.5
        s+=0.28*min(MISS[i],15)/15.0
        s-=0.22*HOT[i].get(n,0)
        sc[n]=s
    order=[n for n,_ in sorted(sc.items(),key=lambda z:-z[1])]
    recs.append(dict(d=r['d'],p=r['p'],g=g,sp=r['sp'],order=order))
print('=== top-k 选码（打分排序）===')
print('  k    命中率    净赚/期   EV')
for k in (33,35,36,38,40,42):
    n=0;h=0;t=0;net=0
    for r in recs:
        c=set(r['order'][:k]); kk=len(c)
        hit=1 if r['sp'] in c else 0
        n+=1;h+=hit;t+=kk;net+=47*hit-kk
    print('  %2d  %6.2f%%  %+7.2f  %+6.1f%%'%(k,h*100.0/n,net*1.0/n,net*100.0/t))
print()
print('=== 对照：固定 L4全 42码 ===')
n=0;h=0;t=0;net=0
for r in recs:
    y=int(next(x for x in rows if x['d']==r['d'] and x['p']==r['p'])['hkd'][:4])
    g=r['g'];S,T=g.split('/');O=OPP[g].split('/')
    c=cs(y,S,T,METH[g])|cs(y,O[0],O[1],'∩')|cs(y,S,T,'∪')|cs(y,O[0],O[1],'∪')
    hit=1 if r['sp'] in c else 0
    n+=1;h+=hit;t+=len(c);net+=47*hit-len(c)
print('  42码 %.2f%% %+.2f %+.1f%%'%(h*100.0/n,net*1.0/n,net*100.0/t))
