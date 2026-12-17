import json,numpy as np
from collections import defaultdict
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
OPP={'147/147':'0369/0369','258/258':'0369/0369','258/0369':'258/147','0369/147':'258/258'}
def L3(y,g):
    S,T=g.split('/');O=OPP[g].split('/')
    return cs(y,S,T)|set(m for m in range(1,50) if rx(m,y)==O[0] and rt(m)==O[1])
n=len(rows);ys=[int(r['hkd'][:4]) for r in rows]
sp=[r['sp'] for r in rows];hp=[r['hksp'] for r in rows];hkd=[r['hkd'] for r in rows];ds=[r['d'] for r in rows]
def T1(i):
    return i>0 and rows[i]['g']=='147/147' and hd(sp[i-1])==0 and hd(hp[i])==0 and sp[i-1]<=24
def T2(i):
    return i>0 and rows[i]['g']=='258/258' and rx(int(sp[i-1]),ys[i-1])=='147' and rt(int(hp[i]))=='0369' and hd(sp[i-1])==4
def T3(i):
    return rows[i]['g']=='258/0369' and rx(int(hp[i]),int(hkd[i][:4]))=='0369' and rt(int(hp[i]))=='0369' and hd(sp[i-1])==2 and i>0
def ev(rs):
    h=sum(r['hit'] for r in rs);t=sum(r['k'] for r in rs);nn=len(rs)
    if nn==0:return dict(n=0)
    net=47*h-t
    return dict(n=nn,rate=round(h*100.0/nn,2),codes=round(t*1.0/nn,2),net=round(net*1.0/nn,2),
      per_month=round(nn/82.0,2),miss_month=round((nn-h)/82.0,2),net_month=round(net/82.0,0))
def mk(trig):
    out=[]
    for i in range(n):
        if not trig(i): continue
        g=rows[i]['g'];c=sorted(L3(ys[i],g));k=len(c)
        out.append(dict(d=ds[i],p=str(rows[i]['p']),g=g,k=k,c=c,sp=sp[i],hit=1 if sp[i] in c else 0,npt=47*(1 if sp[i] in c else 0)-k,i=i))
    return out
R1=mk(T1);R2=mk(T2);R3=mk(T3)
for nm,R in [('T1',R1),('T2',R2),('T3',R3)]:
    e=ev(R)
    yr=defaultdict(lambda:[0,0])
    for r in R: yr[r['d'][:4]][0]+=1; yr[r['d'][:4]][1]+=r['hit']
    print(nm,e)
    print('  ',' '.join('%s:%d/%d'%(y,v[1],v[0]) for y,v in sorted(yr.items())))
# 合并，每月限 k 次
for KM in [1,2,999]:
    allr=sorted(R1+R2+R3,key=lambda x:(x['d'],int(x['p'])))
    cnt=defaultdict(int);sel=[]
    for r in allr:
        m=r['d'][:7]
        if cnt[m]<KM: sel.append(r); cnt[m]+=1
    print('合并 月限%d'%KM, ev(sel))
# T1 头集收缩
for hs in [[0,2,3,4],[0,2,4],[0,4],[0,2,3],[0]]:
    rs=[r for r in R1 if all(hd(x) in hs for x in r['c']) or False]
    # 重新按头集裁
    out=[]
    for r in R1:
        i=r['i'];c=[x for x in sorted(L3(ys[i],'147/147')) if hd(x) in hs];k=len(c)
        out.append(dict(d=r['d'],k=k,c=c,hit=1 if sp[i] in c else 0,npt=47*(1 if sp[i] in c else 0)-k,i=i))
    print('T1 头集%s'%hs, ev(out))
json.dump(dict(T1=R1,T2=R2,T3=R3),open('opt2_data.json','w'),ensure_ascii=False,default=int)
