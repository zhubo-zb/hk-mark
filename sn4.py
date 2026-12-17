import json,numpy as np,itertools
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
GS=['0369/147','147/0369','258/0369','0369/258','0369/0369','147/147','258/258','147/258','258/147']
n=len(rows);ys=[int(r['hkd'][:4]) for r in rows]
sp=np.array([r['sp'] for r in rows]);hp=np.array([r['hksp'] for r in rows])
hkd=np.array([r['hkd'] for r in rows]);dt=np.array([r['d'] for r in rows])
SS=np.array([r['g'].split('/')[0] for r in rows]);TT=np.array([r['g'].split('/')[1] for r in rows])
H=np.zeros((36,n));K=np.zeros(36);idx=0
build={}
for g in GS:
    S,T=g.split('/');O=OPP[g].split('/')
    for i in range(n):
        yy=ys[i]
        b=cs(yy,S,T)
        oi=set(m for m in range(1,50) if rx(m,yy)==O[0] and rt(m)==O[1])
        ou=set(m for m in range(1,50) if rx(m,yy)==O[0] or rt(m)==O[1])
        build[(g,1,i)]=b;build[(g,2,i)]=b|oi;build[(g,3,i)]=b|oi;build[(g,4,i)]=b|oi|ou
    for li in range(1,5):
        kk=np.mean([len(build[(g,li,i)]) for i in range(n)])
        for i in range(n):
            H[idx,i]=1 if sp[i] in build[(g,li,i)] else 0
        K[idx]=kk;idx+=1
labs=[(g,li) for g in GS for li in range(1,5)]
def lagS(a):
    b=np.roll(a,1).astype(object);b[0]='X';return b
def lagI(a):
    b=np.roll(a,1).astype(int);b[0]=-99;return b
spS=lagS(np.array([rx(int(sp[i]),ys[i]) for i in range(n)]))
spT=lagS(np.array([rt(int(sp[i])) for i in range(n)]))
spH=lagI(np.array([hd(int(sp[i])) for i in range(n)]))
spOdd=lagI(np.array([int(sp[i])%2 for i in range(n)]))
spBig=lagI(np.array([1 if sp[i]>=25 else 0 for i in range(n)]))
hpS=np.array([rx(int(hp[i]),int(hkd[i][:4])) for i in range(n)])
hpT=np.array([rt(int(hp[i])) for i in range(n)])
hpH=np.array([hd(int(hp[i])) for i in range(n)])
pR=np.array([rt(int(r['p'])%10) for r in rows])
M=np.array([int(r['d'][5:7]) for r in rows])
COND=[]
for R in ['147','258','0369']:
    COND.append(('L肖'+R, spS==R));COND.append(('L尾'+R, spT==R))
    COND.append(('H肖'+R, hpS==R));COND.append(('H尾'+R, hpT==R))
    COND.append(('G肖'+R, SS==R));COND.append(('G尾'+R, TT==R))
for h in range(5):
    COND.append(('L头%d'%h, spH==h));COND.append(('H头%d'%h, hpH==h))
COND.append(('L奇',spOdd==1));COND.append(('L偶',spOdd==0))
COND.append(('L小',spBig==0));COND.append(('L大',spBig==1))
mk=[(nm,m.astype(float)) for nm,m in COND]
print('conds',len(mk))
half=int(n*0.5)
H1=H[:,:half];H2=H[:,half:]
cands=[]
for a,b,c in itertools.combinations(range(len(mk)),3):
    m=mk[a][1]*mk[b][1]*mk[c][1]
    c1=m[:half].sum();c2=m[half:].sum()
    if c1<35 or c1>120 or c2<25: continue
    p1=(H1*m[:half]).sum(axis=1)/c1
    p2=(H2*m[half:]).sum(axis=1)/c2
    for j in range(36):
        ev1=(47*p1[j]-K[j])/K[j]*100;ev2=(47*p2[j]-K[j])/K[j]*100
        if ev1<10 or ev2<10: continue
        cands.append((round(min(ev1,ev2),2),round(p1[j]*100,2),round(p2[j]*100,2),round(K[j],1),int(c1),int(c2),labs[j][0],labs[j][1],mk[a][0]+'+'+mk[b][0]+'+'+mk[c][0]))
cands.sort(reverse=True)
out=['MIN%+.1f 前%.1f%% 后%.1f%% %d码 %d/%d %s L%d %s'%x for x in cands[:25]]
print('\n'.join(out[:25]))
print('total',len(cands))
