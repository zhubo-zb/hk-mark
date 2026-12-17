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
allr=[dict(d=r['d'],p=r['p'],sp=r['sp'],hkd=r['hkd'],hksp=r['hksp']) for r in rows]
def stat(rs,pool,lab,show=True):
    n=len(rs);k=len(pool)
    if n<20: 
        if show: print('%-30s n=%d 样本薄'%(lab,n))
        return None
    h=sum(1 for r in rs if r['sp'] in pool)
    half=n//2
    h1=sum(1 for r in rs[:half] if r['sp'] in pool)
    h2=sum(1 for r in rs[half:] if r['sp'] in pool)
    ev=(47*h/n-k)/k*100
    ba=k*100.0/47
    sg=(47*h/n-k)
    if show:
        print('%-30s n=%4d 码=%2d 命中%6.2f%% 保本%6.2f%% EV%+7.2f%% 每期%+6.2f 前半%6.2f%% 后半%6.2f%%'%(lab,n,k,h*100.0/n,ba,ev,sg,h1*100.0/half,h2*100.0/(n-half)))
    return dict(n=n,k=k,rate=h*100.0/n,ev=ev,sg=sg,h1=h1*100.0/half,h2=h2*100.0/(n-half))
print('=== 147集按头拆 ===')
for h in range(5):
    p=sorted(x for x in U if hd(x)==h)
    stat(allr,p,'%d头 %s'%(h,p))
print()
print('=== 头组合 ===')
import itertools
for comb in [(0,),(4,),(0,4),(0,1),(0,2),(0,3),(1,),(2,),(3,),(1,2),(2,3),(3,4),(0,4,2),(0,4,3),(0,1,2,3,4)]:
    p=sorted(x for x in U if hd(x) in comb)
    stat(allr,p,'头%s (%d码)'%(str(comb),len(p)))
print()
print('=== 最优子集 + 港彩/上期条件 ===')
B=sorted(x for x in U if hd(x) in (0,4))
T3=sorted(x for x in U if hd(x)==0)
def cond(f): return [allr[i] for i in range(1,len(allr)) if f(allr[i-1])]
print('--- 全 0+4头 9码 各条件 ---')
for lab,f in [('全期',lambda p:True),
    ('上期258肖',lambda p: zof(p['sp'],int(p['d'][:4])) in ('蛇','虎','猪','羊')),
    ('上期147肖',lambda p: zof(p['sp'],int(p['d'][:4])) in ('马','兔','鼠','猴')),
    ('上期0369肖',lambda p: zof(p['sp'],int(p['d'][:4])) in ('龙','牛','狗','鸡')),
    ('上期258尾',lambda p: rt(p['sp'])==258),
    ('上期147尾',lambda p: rt(p['sp'])==147),
    ('上期0369尾',lambda p: rt(p['sp'])==369),
    ('上期是0头',lambda p: hd(p['sp'])==0),
    ('上期是4头',lambda p: hd(p['sp'])==4),
    ('上期是1头',lambda p: hd(p['sp'])==1)]:
    rs=[allr[i] for i in range(1,len(allr)) if f(allr[i-1])]
    stat(rs,B,'9码@'+lab)
print()
print('--- 0头3码 01 04 07 各条件 ---')
for lab,f in [('全期',lambda p:True),
    ('上期258肖',lambda p: zof(p['sp'],int(p['d'][:4])) in ('蛇','虎','猪','羊')),
    ('上期147肖',lambda p: zof(p['sp'],int(p['d'][:4])) in ('马','兔','鼠','猴')),
    ('上期0369肖',lambda p: zof(p['sp'],int(p['d'][:4])) in ('龙','牛','狗','鸡')),
    ('上期258尾',lambda p: rt(p['sp'])==258),
    ('上期147尾',lambda p: rt(p['sp'])==147),
    ('上期0369尾',lambda p: rt(p['sp'])==369)]:
    rs=[allr[i] for i in range(1,len(allr)) if f(allr[i-1])]
    stat(rs,T3,'3码@'+lab)
