import json, collections
Z=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def off(y): return (2026-y)%12
def ani(n,y): n=((n-1)%49+49)%49+1; return Z[((n-1)%12+off(y))%12]
def mmul(n,y,zero='鸡'):
    r=(n//10)*(n%10)%12
    if r==0: return Z[((Z.index(zero)+off(y))%12+12)%12]
    return Z[((r-1)+off(y))%12]
D=json.load(open('ao_draws.json'))
for d in D: d['y']=int(d['date'][:4])
def zsp(d): return ani(d['sp'],d['y'])
def hot(i,n,top=1):
    c=collections.Counter(zsp(D[j]) for j in range(max(0,i-n),i))
    return [z for z,_ in c.most_common(top)] if c else []
def hotcnt(i,n,z):
    return sum(1 for j in range(max(0,i-n),i) if zsp(D[j])==z)
def kills(i):
    p=D[i-1];y=p['y'];pm=p['nums'];sp=p['sp'];k={}
    k['M1']=mmul(max(pm)-min(pm),y);k['M2']=mmul(sum(pm),y);k['M3']=mmul(sp,y)
    k['N5']=mmul(abs(sp-min(pm)),y);k['N6b']=ani(min(pm)+2,y);k['TM']=ani(sp,y)
    if i>=3: k['N7b']=ani(min(D[i-2]['nums'])+3,D[i-2]['y'])
    if i>=2:
        a1=zsp(D[i-1]);a2=zsp(D[i-2])
        if a1==a2: k['CONSEC']=a1
    return k
def ev(fn,label):
    ok=t=0;ok3=t3=0;ok6=t6=0
    for i in range(8,len(D)):
        z=fn(i)
        if not z: continue
        act=zsp(D[i]);hit=act!=z
        t+=1;ok+=hit
        if i>=len(D)-300:t3+=1;ok3+=hit
        if i>=len(D)-1000:t6+=1;ok6+=hit
    print(f"{label:38s} 全{ok/t*100:6.2f}%({t:4d}) 近1000 {ok6/t6*100:6.2f}% 近300 {ok3/t3*100:6.2f}%")
# 现役叠层
def cur(i):
    k=kills(i)
    if 'CONSEC' in k: return k['CONSEC']
    h=hot(i,5)[0]; c=hotcnt(i,5,h)
    if c>=2: return h
    if 'N7b' in k: return k['N7b']
    return h
ev(cur,'现役主杀(叠层)')
# 1 自适应：近60期最优法
POOL=['CONSEC','M1','M2','M3','N5','N6b','N7b','TM']
def adapt(i,w=60):
    sc={m:[0,0] for m in POOL}
    for j in range(max(8,i-w),i):
        k=kills(j); act=zsp(D[j])
        for m in POOL:
            if m in k: sc[m][1]+=1; sc[m][0]+= (act!=k[m])
    cand=[(v[0]/v[1],m) for m,v in sc.items() if v[1]>5]
    if not cand: return None
    m=max(cand)[1]; k=kills(i); return k.get(m)
ev(adapt,'自适应择法(近60期最优)')
# 2 热肖 count==1 时用近8期热
def v2(i):
    k=kills(i)
    if 'CONSEC' in k: return k['CONSEC']
    h5=hot(i,5)[0]; c=hotcnt(i,5,h5)
    if c>=2: return h5
    return hot(i,8)[0]
ev(v2,'热5≥2次 else 热8')
# 3 热肖 count==1 时用 M3
def v3(i):
    k=kills(i)
    if 'CONSEC' in k: return k['CONSEC']
    h5=hot(i,5)[0]; c=hotcnt(i,5,h5)
    if c>=2: return h5
    return k.get('M3')
ev(v3,'热5≥2次 else M3')
# 4 热肖 count==1 时用 TM
def v4(i):
    k=kills(i)
    if 'CONSEC' in k: return k['CONSEC']
    h5=hot(i,5)[0]; c=hotcnt(i,5,h5)
    if c>=2: return h5
    return k.get('TM')
ev(v4,'热5≥2次 else TM')
# 5 反向：杀热肖对宫(6肖外)
def opp(z): return Z[(Z.index(z)+6)%12]
def v5(i):
    k=kills(i)
    if 'CONSEC' in k: return k['CONSEC']
    h5=hot(i,5)[0]; c=hotcnt(i,5,h5)
    if c>=2: return opp(h5)
    return k.get('N7b')
ev(v5,'热5≥2次→杀对宫 else N7b')
# 6 热肖 count==1 且 N7b==热肖 时改用 M2
def v6(i):
    k=kills(i)
    if 'CONSEC' in k: return k['CONSEC']
    h5=hot(i,5)[0]; c=hotcnt(i,5,h5)
    if c>=2: return h5
    n7=k.get('N7b')
    if n7 and n7==h5: return k.get('M2')
    return n7 or h5
ev(v6,'热5≥2次 else N7b(撞热肖改M2)')
