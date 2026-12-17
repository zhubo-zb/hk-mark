import json,numpy as np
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
def build(y,g,li):
    S,T=g.split('/');O=OPP[g].split('/')
    u=set(cs(y,S,T))
    if li>=2:u|=set(m for m in range(1,50) if rx(m,y)==O[0] and rt(m)==O[1])
    if li>=3:u|=set(cs(y,S,T))
    if li>=4:u|=set(m for m in range(1,50) if rx(m,y)==O[0] or rt(m)==O[1])
    return sorted(u)
n=len(rows);ys=[int(r['hkd'][:4]) for r in rows]
sp=np.array([r['sp'] for r in rows]);hp=np.array([r['hksp'] for r in rows])
hkd=np.array([r['hkd'] for r in rows]); dt=np.array([r['d'] for r in rows])
H=np.zeros((n,));K=np.zeros(n)
CASES=[
 ('A','147/147',3,lambda i: (i>0 and hd(sp[i-1])==0 and hd(hp[i])==0)),
 ('B','147/147',3,lambda i: (i>0 and rx(int(sp[i-1]),ys[i-1])=='147' and hd(sp[i-1])==0)),
 ('C','147/0369',1,lambda i: (i>0 and rt(int(sp[i-1]))=='147' and hd(hp[i])==3)),
 ('D','258/258',1,lambda i: (rx(int(hp[i]),int(hkd[i][:4]))=='147' and hd(hp[i])==3)),
 ('E','147/147',3,lambda i: (i>0 and hd(sp[i-1])==0)),
 ('F','147/147',3,lambda i: (hd(hp[i])==0)),
]
out=[]
for tag,g,li,f in CASES:
    parts=[]
    for i in range(n):
        y=ys[i];c=build(y,g,li)
        if not f(i): continue
        hit=1 if sp[i] in c else 0
        parts.append((dt[i][:4],hit,len(c)))
    tot=len(parts);h=sum(p[1] for p in parts);k=np.mean([p[2] for p in parts])
    rate=h*100.0/max(tot,1); ev=(47*h-k*tot)/tot/k*100 if tot else 0
    out.append('%s %s L%d: %d次 月中%.2f %.1f码 命中%.2f%% EV%+.2f'%(tag,g,li,tot,tot/82.0,k,rate,ev))
    yr={}
    for y,h2,k2 in parts: yr.setdefault(y,[0,0,0]); yr[y][0]+=1; yr[y][1]+=h2; yr[y][2]+=k2
    out.append('   '+'  '.join('%s:%d/%d'%(y,v[1],v[0]) for y,v in sorted(yr.items())))
open('sn3_log.txt','w').write('\n'.join(out))
print('\n'.join(out))
