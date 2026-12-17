import json
rows=json.load(open('full_rows.json'))
Z=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def zof(n,y):
    o=((2026-y)%12+12)%12
    return Z[(n-1+o)%12]
def rt(n):
    t=n%10
    return 147 if t in (1,4,7) else (258 if t in (2,5,8) else 369)
def hd(n): return 0 if n<10 else n//10
S=set(n for n in range(1,50) if zof(n,2026) in ('马','兔','鼠','猴'))
W=set(n for n in range(1,50) if rt(n)==147)
U=S|W
allr=[dict(d=r['d'],p=r['p'],sp=r['sp']) for r in rows]
def stat(rs,pool,lab):
    n=len(rs);k=len(pool)
    if n<20: print('%-40s n=%3d 薄'%(lab,n));return
    h=sum(1 for r in rs if r['sp'] in pool)
    half=n//2;h1=sum(1 for r in rs[:half] if r['sp'] in pool);h2=h-h1
    print('%-40s n=%3d 码=%2d 命中%6.2f%% 保本%6.2f%% EV%+7.2f%% 每期%+5.2f 前%6.2f 后%6.2f'%(lab,n,k,h*100.0/n,k*100.0/47,(47*h/n-k)/k*100,47*h/n-k,h1*100.0/half,h2*100.0/(n-half)))
def sel(f): return [allr[i] for i in range(1,len(allr)) if f(allr[i-1])]
P={'9码 0+4头':sorted(x for x in U if hd(x) in (0,4)),
   '17码 147肖':sorted(S),'25码 并集':sorted(U),'7码 交集':sorted(S&W)}
groups=[
 ('上期0头 & 258肖 & 258尾', lambda p: hd(p['sp'])==0 and zof(p['sp'],int(p['d'][:4])) in ('蛇','虎','猪','羊') and rt(p['sp'])==258),
 ('上期0头 & 258肖 & 非258尾', lambda p: hd(p['sp'])==0 and zof(p['sp'],int(p['d'][:4])) in ('蛇','虎','猪','羊') and rt(p['sp'])!=258),
 ('上期0头 & 非258肖', lambda p: hd(p['sp'])==0 and zof(p['sp'],int(p['d'][:4])) not in ('蛇','虎','猪','羊')),
 ('上期0头(全部)', lambda p: hd(p['sp'])==0),
]
for gl,f in groups:
    rs=sel(f)
    print('### %s  n=%d'%(gl,len(rs)))
    for k,p in P.items(): stat(rs,p,'  '+k)
    print()
print('=== 348 这期(347开02)所属格的逐期明细：上期0头&258肖&258尾，最近20次 ===')
rs=sel(lambda p: hd(p['sp'])==0 and zof(p['sp'],int(p['d'][:4])) in ('蛇','虎','猪','羊') and rt(p['sp'])==258)
B=P['9码 0+4头']
for r in rs[-20:]:
    print('  %s 第%s期 开%2d %s'%(r['d'],r['p'],r['sp'],'中' if r['sp'] in B else '—'))
