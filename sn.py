import json,numpy as np,itertools
rows=json.load(open('full_rows.json'))
Z26=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def zoff(y): return ((2026-y)%12+12)%12
def zodiac(n,y): return Z26[(n-1+zoff(y))%12]
def rzd(z,y):
    mn=min(n for n in range(1,50) if zodiac(n,y)==z)
    t=mn%10
    return '147' if t in (1,4,7) else ('258' if t in (2,5,8) else '0369')
def rx(n,y): return rzd(zodiac(n,y),y)
def rt(n):
    t=n%10
    return '147' if t in (1,4,7) else ('258' if t in (2,5,8) else '0369')
def hd(n): return 0 if n<10 else n//10
def cs(y,S,T):
    return set(n for n in range(1,50) if rx(n,y)==S or rt(n)==T)
OPP={'147/147':'0369/0369','0369/0369':'147/147','258/258':'0369/0369',
'0369/147':'258/258','147/0369':'258/147','258/0369':'258/147','0369/258':'147/0369','147/258':'258/147','258/147':'147/258'}
GS=['0369/147','147/0369','258/0369','0369/258','0369/0369','147/147','258/258','147/258','258/147']
def build(y,g,li):
    S,T=g.split('/');O=OPP[g].split('/')
    u=set(cs(y,S,T))
    if li>=2:u|=set(n for n in range(1,50) if rx(n,y)==O[0] and rt(n)==O[1])
    if li>=3:u|=set(cs(y,S,T))
    if li>=4:u|=set(n for n in range(1,50) if rx(n,y)==O[0] or rt(n)==O[1])
    return sorted(u)
n=len(rows); ys=[int(r['hkd'][:4]) for r in rows]
sp=np.array([r['sp'] for r in rows]); hp=np.array([r['hksp'] for r in rows])
spd=np.array([r['d'] for r in rows]); hkd=np.array([r['hkd'] for r in rows])
SS=np.array([r['g'].split('/')[0] for r in rows]); TT=np.array([r['g'].split('/')[1] for r in rows])
H=np.zeros((36,n));K=np.zeros(36)
idx=0
for g in GS:
    for li in range(1,5):
        karr=[]
        for i in range(n):
            c=build(ys[i],g,li);karr.append(len(c))
            H[idx,i]=1 if sp[i] in c else 0
        K[idx]=np.mean(karr); idx+=1
labs=[(g,li) for g in GS for li in range(1,5)]
def ler(nn): 
    t=nn%10
    return '147' if t in (1,4,7) else ('258' if t in (2,5,8) else '0369')
spS=np.array([rx(int(sp[i]),ys[i]) for i in range(n)])
spT=np.array([rt(int(sp[i])).replace('147','1').replace('258','2').replace('0369','0') for i in range(n)])
spT=np.array([rt(int(sp[i])) for i in range(n)])
hpT=np.array([rt(int(hp[i])) for i in range(n)])
hpS=np.array([rx(int(hp[i]),int(hkd[i][:4])) for i in range(n)])
pnum=np.array([int(r['p']) for r in rows]); pt=np.array([int(r['p'])%10 for r in rows])
COND=[]
for R in ['147','258','0369']:
    COND.append(('澳特肖'+R, spS==R))
for R in ['147','258','0369']:
    COND.append(('澳特尾'+R, spT==R))
for R in ['147','258','0369']:
    COND.append(('港特肖'+R, hpS==R))
for R in ['147','258','0369']:
    COND.append(('港特尾'+R, hpT==R))
for h in range(5):
    COND.append(('澳特头%d'%h, np.array([hd(int(x))==h for x in sp])))
for h in range(5):
    COND.append(('港特头%d'%h, np.array([hd(int(x))==h for x in hp])))
for R in ['147','258','0369']:
    COND.append(('期号'+R, np.array([ler(x)==R for x in pt])))
COND.append(('澳特小',sp<=24));COND.append(('澳特大',sp>=25))
COND.append(('澳特奇',sp%2==1));COND.append(('澳特偶',sp%2==0))
COND.append(('港特小',hp<=24));COND.append(('港特大',hp>=25))
COND.append(('港特奇',hp%2==1));COND.append(('港特偶',hp%2==0))
for R in ['147','258','0369']:
    COND.append(('格肖'+R, SS==R))
for R in ['147','258','0369']:
    COND.append(('格尾'+R, TT==R))
masks=[(nm,m.astype(float)) for nm,m in COND]
combos=list(masks)+[(a[0]+'+'+b[0], a[1]*b[1]) for a,b in itertools.combinations(masks,2)]
res=[]
for nm,m in combos:
    cnt=m.sum()
    if cnt<60 or cnt>260: continue
    p=(H*m).sum(axis=1)/cnt
    net=47*p-K
    for j in range(36):
        ev=net[j]/K[j]*100
        res.append((round(ev,2),round(p[j]*100,2),round(K[j],1),int(cnt),labs[j][0],labs[j][1],nm))
res.sort(reverse=True)
out=[]
for r in res[:40]:
    out.append('EV%+.2f 命中%.2f%% %d码 %d次 %s L%d  %s'%r)
open('sn_log.txt','w').write('\n'.join(out))
print('\n'.join(out[:22]))
