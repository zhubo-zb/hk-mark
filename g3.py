import json
from collections import defaultdict, Counter
rows=json.load(open('full_rows.json'))
Z26=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def zoff(y): return ((2026-y)%12+12)%12
def zodiac(n,y): return Z26[(n-1+zoff(y))%12]
def rx(n,y):
    mn=min(m for m in range(1,50) if zodiac(m,y)==zodiac(n,y));t=mn%10
    return '147' if t in (1,4,7) else ('258' if t in (2,5,8) else '0369')
def rt(n):
    t=n%10
    return '147' if t in (1,4,7) else ('258' if t in (2,5,8) else '0369')
def hd(n): return 0 if n<10 else n//10
def cs(y,S,T): return set(m for m in range(1,50) if rx(m,y)==S or rt(m)==T)
OPP={'147/147':'0369/0369','0369/0369':'147/147','258/258':'0369/0369','0369/147':'258/258',
'147/0369':'258/147','258/0369':'258/147','0369/258':'147/0369','147/258':'258/147','258/147':'147/258'}
def lay(y,g,li):
    S,T=g.split('/');O=OPP[g].split('/');b=cs(y,S,T)
    if li==1:return sorted(b)
    if li in (2,3):return sorted(b|set(m for m in range(1,50) if rx(m,y)==O[0] and rt(m)==O[1]))
    return sorted(b|set(m for m in range(1,50) if rx(m,y)==O[0] and rt(m)==O[1])|set(m for m in range(1,50) if rx(m,y)==O[0] or rt(m)==O[1]))
TRIG={'双0头':lambda i: hd(rows[i-1]['sp'])==0 and hd(rows[i]['hksp'])==0,
'港0+上147肖':lambda i: hd(rows[i]['hksp'])==0 and rx(rows[i-1]['sp'],int(rows[i-1]['hkd'][:4]))=='147',
'双0头+上147肖':lambda i: hd(rows[i-1]['sp'])==0 and hd(rows[i]['hksp'])==0 and rx(rows[i-1]['sp'],int(rows[i-1]['hkd'][:4]))=='147'}
for tn,f in TRIG.items():
    for li in (1,2,4):
        tot=0;h=0;k=0;byg=defaultdict(lambda:[0,0]);byy=defaultdict(lambda:[0,0])
        for i in range(1,len(rows)):
            if not f(i): continue
            y=int(rows[i]['hkd'][:4]);g=rows[i]['g'];c=lay(y,g,li)
            tot+=1;k+=len(c)
            if rows[i]['sp'] in c: h+=1;byg[g][0]+=1;byg[g][1]+=0
            else: byg[g][0]+=1;byg[g][1]+=1
            byy[rows[i]['d'][:4]][0]+=1
            if rows[i]['sp'] not in c: byy[rows[i]['d'][:4]][1]+=1
        avgk=k/tot if tot else 0
        print('%s L%d: %d次 月%.2f %.1f码 命中%.2f%% EV%+.1f%%'%(tn,li,tot,tot/82,avgk,h*100.0/max(tot,1),(47*h-k)/k*100 if k else 0))
        print('   格分布:',' '.join('%s:%d/%d'%(g,v[0],v[1]) for g,v in byg.items()))
        print('   年错:',' '.join('%s:%d/%d'%(y,v[1],v[0]) for y,v in sorted(byy.items())))
