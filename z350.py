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
    if n<25: print('%-34s n=%3d 样本薄'%(lab,n));return None
    h=sum(1 for r in rs if r['sp'] in pool)
    half=n//2;h1=sum(1 for r in rs[:half] if r['sp'] in pool);h2=h-h1
    ev=(47*h/n-k)/k*100
    print('%-34s n=%4d 码=%2d 命中%6.2f%% 保本%6.2f%% EV%+7.2f%% 每期%+5.2f 月%+5.1f 前%6.2f 后%6.2f'%(lab,n,k,h*100.0/n,k*100.0/47,ev,47*h/n-k,(47*h-k)/82.0,h1*100.0/half,h2*100.0/(n-half)))
    return dict(n=n,k=k,h=h,rate=h*100.0/n,ev=ev)
c0=[allr[i] for i in range(1,len(allr)) if hd(allr[i-1]['sp'])==0]
c1=[allr[i] for i in range(1,len(allr)) if hd(allr[i-1]['sp'])==0 and zof(allr[i-1]['sp'],int(allr[i-1]['d'][:4])) in ('蛇','虎','猪','羊')]
c2=[allr[i] for i in range(1,len(allr)) if hd(allr[i-1]['sp'])==0 and rt(allr[i-1]['sp'])==258]
print('=== 上期特码 0 头（n=%d）→ 买 147 集的不同切法 ==='%len(c0))
for h in range(5):
    p=sorted(x for x in U if hd(x)==h)
    stat(c0,p,'  %d头 %s'%(h,p))
for comb in [(0,4),(0,1),(0,4,1),(0,4,2),(0,4,1,2),(0,1,2,3,4)]:
    p=sorted(x for x in U if hd(x) in comb)
    stat(c0,p,'  头%s %d码'%(str(comb),len(p)))
stat(c0,sorted(S),'  全147肖17码')
stat(c0,sorted(W),'  全147尾15码')
stat(c0,sorted(U),'  并集25码')
stat(c0,sorted(S&W),'  交集7码')
print()
print('=== 叠加：上期0头 + 上期258肖 (n=%d) ==='%len(c1))
B=sorted(x for x in U if hd(x) in (0,4))
stat(c1,B,'9码 0+4头')
stat(c1,sorted(U),'25码')
print('=== 叠加：上期0头 + 上期258尾 (n=%d) ==='%len(c2))
stat(c2,B,'9码 0+4头')
stat(c2,sorted(U),'25码')
print()
print('=== 逐年：上期0头 → 9码 ===')
yy={}
for r in c0:
    y=r['d'][:4];a=yy.setdefault(y,[0,0]);a[0]+=1;a[1]+= (1 if r['sp'] in B else 0)
for y in sorted(yy):
    v=yy[y]
    print('  %s 出手%3d 中%3d 命中%5.1f%% 净%+4d'%(y,v[0],v[1],v[1]*100.0/v[0],47*v[1]-9*v[0]))
print()
print('=== 最近20次触发 ===')
for r in c0[-20:]:
    print('  %s 第%s期 上期%s→开%s %s'%(r['d'],r['p'],'0头',r['sp'],'中' if r['sp'] in B else '—'))
