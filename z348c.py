import json
rows=json.load(open('full_rows.json'))
Z=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def zof(n,y):
    o=((2026-y)%12+12)%12
    return Z[(n-1+o)%12]
def rt(n):
    t=n%10
    return 147 if t in (1,4,7) else (258 if t in (2,5,8) else 369)
S=[n for n in range(1,50) if zof(n,2026) in ('马','兔','鼠','猴')]
W=[n for n in range(1,50) if rt(n)==147]
U=sorted(set(S)|set(W)); I=sorted(set(S)&set(W))
Q=[n for n in U if n<10 or 40<=n<=49]
print('并集25',U)
print('交集7',I)
print('0+4头内的147',Q, len(Q))
allr=[dict(d=r['d'],p=r['p'],sp=r['sp']) for r in rows]
def ev(rs,pool,lab):
    n=len(rs);k=len(pool);h=sum(1 for r in rs if r['sp'] in pool)
    if not n: return
    print('%-38s n=%3d 码=%d 中=%3d 命中%5.2f%% 保本%5.2f%% EV%+.2f%% 每期净%+.2f 月净%+.0f'%(lab,n,k,h,h*100.0/n,k*100.0/47,(47*h/n-k)/k*100,(47*h/n-k),(47*h-k)/82.0))
def cond(f): return [allr[i] for i in range(1,len(allr)) if f(allr[i-1])]
c0=allr
c1=cond(lambda p: zof(p['sp'],int(p['d'][:4])) in ('蛇','虎','猪','羊'))
c2=cond(lambda p: rt(p['sp'])==258)
c3=cond(lambda p: zof(p['sp'],int(p['d'][:4])) in ('蛇','虎','猪','羊') and rt(p['sp'])==258)
for lab,rs in [('全期',c0),('上期258肖',c1),('上期258尾',c2),('上期258肖+258尾',c3)]:
    ev(rs,U,'25码 147肖∪147尾 [%s]'%lab)
    ev(rs,I,' 7码 交集 [%s]'%lab)
    ev(rs,Q,' 8码 0+4头内147 [%s]'%lab)
    print()
