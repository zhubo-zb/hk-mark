import json
from collections import defaultdict
rows=json.load(open('full_rows.json'))
Z=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def zof(n,y):
    o=((2026-y)%12+12)%12
    return Z[(n-1+o)%12]
def rt(n):
    t=n%10
    return 147 if t in (1,4,7) else (258 if t in (2,5,8) else 369)
def rl(n): return rt(n)
# 2026 147肖 集合
S147=[n for n in range(1,50) if (zof(n,2026) in ('马','兔','鼠','猴'))]
W147=[n for n in range(1,50) if rt(n)==147]
UN=set(S147)|set(W147)
C24=sorted(set(range(1,50))-UN)
print('147肖',S147)
print('147尾',W147)
print('并集',sorted(UN),len(UN))
print('补集',C24,len(C24))
C10=[n for n in C24 if n<10 or 40<=n<=49]
print('补集内0头+4头',C10,len(C10))
def ev(rs,pool,label):
    n=len(rs)
    if not n: print(label,'空');return
    h=sum(1 for r in rs if r['sp'] in pool)
    k=len(pool)
    print(label,'n=%d 码=%d 中=%d 命中%.2f%% 保本%.2f%% 每期净%+.2f 月净%+.0f'%(n,k,h,h*100.0/n,k*100.0/47,(47*h/n-k),(47*h-k)/82.0))
allr=[dict(d=r['d'],p=r['p'],sp=r['sp']) for r in rows]
ev(allr,C24,'全期 补集24码')
ev(allr,C10,'全期 补集内0+4头10码')
def cond(fn):
    return [allr[i] for i in range(1,len(allr)) if fn(allr[i-1])]
c1=cond(lambda p: zof(p['sp'],int(p['d'][:4])) in ('蛇','虎','猪','羊'))
c2=cond(lambda p: rt(p['sp'])==258)
c3=cond(lambda p: zof(p['sp'],int(p['d'][:4])) in ('蛇','虎','猪','羊') and rt(p['sp'])==258)
ev(c1,C24,'上期258肖 → 补集24')
ev(c1,C10,'上期258肖 → 补集内10码')
ev(c2,C24,'上期258尾 → 补集24')
ev(c2,C10,'上期258尾 → 补集内10码')
ev(c3,C24,'上期258肖且258尾 → 补集24')
ev(c3,C10,'上期258肖且258尾 → 补集内10码')
# 直接测 25 码本身
ev(allr,sorted(UN),'全期 147肖∪147尾 25码')
ev(c1,sorted(UN),'上期258肖 → 25码')
