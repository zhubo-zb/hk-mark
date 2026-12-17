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
def lay(y,g,li):
    S,T=g.split('/');O=OPP[g].split('/'); b=cs(y,S,T)
    if li==1:return b
    if li in (2,3):return b|set(m for m in range(1,50) if rx(m,y)==O[0] and rt(m)==O[1])
    return b|set(m for m in range(1,50) if rx(m,y)==O[0] and rt(m)==O[1])|set(m for m in range(1,50) if rx(m,y)==O[0] or rt(m)==O[1])
n=len(rows);ys=[int(r['hkd'][:4]) for r in rows]
sp=np.array([r['sp'] for r in rows]);hp=np.array([r['hksp'] for r in rows])
hkd=np.array([r['hkd'] for r in rows]);dt=np.array([r['d'] for r in rows])
def lagS(a):
    b=np.roll(a,1).astype(object);b[0]='X';return b
def lagI(a):
    b=np.roll(a,1).astype(int);b[0]=-99;return b
FE={'L肖':lagS(np.array([rx(int(sp[i]),ys[i]) for i in range(n)])),
 'L尾':lagS(np.array([rt(int(sp[i])) for i in range(n)]),
 ),'L头':lagI(np.array([hd(int(sp[i])) for i in range(n)]),
 ),'L奇':lagI(np.array([int(sp[i])%2 for i in range(n)]),
 ),'L大':lagI(np.array([1 if sp[i]>=25 else 0 for i in range(n)]),
 ),'H肖':np.array([rx(int(hp[i]),int(hkd[i][:4])) for i in range(n)]),
 'H尾':np.array([rt(int(hp[i])) for i in range(n)]),
 'H头':np.array([hd(int(hp[i])) for i in range(n)]),
 }
CONDS=[]
for k,arr in FE.items():
    if k in ('L肖','L尾','H肖','H尾'):
        for R in ['147','258','0369']: CONDS.append((k+R,(arr==R).astype(float)))
    elif k in ('L头','H头'):
        for h in range(5): CONDS.append((k+str(h),(arr==h).astype(float)))
    else:
        CONDS.append((k+'是',(arr==1).astype(float)));CONDS.append((k+'否',(arr==0).astype(float)))
print('conds',len(CONDS))
out=[]
for g in GS:
    idx=[i for i in range(n) if rows[i]['g']==g]
    if len(idx)<90: continue
    half=len(idx)//2
    for li in (1,2,4):
        hit=np.array([1 if sp[i] in lay(ys[i],g,li) else 0 for i in idx])
        ksz=np.mean([len(lay(ys[i],g,li)) for i in idx])
        base=hit.mean()*100
        for a,b in itertools.combinations(range(len(CONDS)),2):
            na,A=CONDS[a];nb,B=CONDS[b]
            m=(A[idx]*B[idx])
            c=m.sum()
            if c<28 or c>90: continue
            c1=m[:half].sum();c2=m[half:].sum()
            if c1<8 or c2<8: continue
            h1=(hit[:half]*m[:half]).sum()/c1;h2=(hit[half:]*m[half:]).sum()/c2
            if min(h1,h2)<0.72: continue
            ev=(47*min(h1,h2)-ksz)/ksz*100
            if ksz>38: continue
            out.append((round(ev,1),round(min(h1,h2)*100,1),round(h1*100,1),round(h2*100,1),round(base,1),round(ksz,1),int(c),na+'+'+nb,g,li))
out.sort(reverse=True)
txt=['EV%+.1f 稳%.0f%% 前%.0f%% 后%.0f%% [基%.0f%%] %d码 %d次 %s | %s L%d'%x for x in out[:40]]
print('\n'.join(txt[:24]))
print('n',len(out))
