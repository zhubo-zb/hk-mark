import json
from collections import Counter
from bisect import bisect_left
ao=[x for x in json.load(open('ao_draws.json')) if x['sp']]
hk=[x for x in json.load(open('hk_draws.json')) if x['sp']]
CNY={2020:'2020-01-25',2021:'2021-02-12',2022:'2022-02-01',2023:'2023-01-22',2024:'2024-02-10',2025:'2025-01-29',2026:'2026-02-17'}
ZY={2020:0,2021:1,2022:2,2023:3,2024:4,2025:5,2026:6}
ZYN=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
def zyidx(d):
    y=int(d[:4]); return ZY[y] if d>=CNY[y] else ZY[y-1]
def sx(n,d): return (zyidx(d)-(n-1)%12)%12
aod=[a['date'] for a in ao]
pairs=[]
for i,x in enumerate(hk):
    lo=bisect_left(aod,x['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    if hi<=lo: continue
    hs=sx(x['sp'],x['date'])
    for j in range(lo,hi): pairs.append((hs, sx(ao[j]['sp'],ao[j]['date']), x, ao[j]))

print('=== 关键：生肖 ≡ 147/258/0369 路（数学恒等，不是巧合）===')
print('  同一生肖的号间隔固定 12，而 12 是 3 的倍数 → 同肖必同路。')
for z in range(12):
    roads=set(((z-(n-1)%12)%12 == z) and n%3 for n in (1,))
    print(f'  {ZYN[z]}肖: ' + ' '.join(f'{n:02d}' for n in range(1,50) if sx(n,'2026-01-01')==z) , end='')
    nums=[n for n in range(1,50) if sx(n,'2026-01-01')==z]
    print(f'   → mod3 = {set(n%3 for n in nums)}')
print()
print('=== 港彩特码“路” -> 澳彩下一期“路” ===')
M=[[0]*3 for _ in range(3)]
for a,b,x,y in pairs: M[x['sp']%3][y['sp']%3]+=1
for r in range(3):
    t=sum(M[r])
    cells='  '.join('澳%d路%5.1f%%'%(r2,100*M[r][r2]/t) for r2 in range(3))
    print('  港%d路(%d期): %s'%(r,t,cells))
print(f'  同路率 {100*sum(M[r][r] for r in range(3))/len(pairs):.2f}%  随机 33.4%')
print()
print('=== 港彩特码“尾” -> 澳彩下一期“尾” ===')
Mt=[[0]*10 for _ in range(10)]
for a,b,x,y in pairs: Mt[x['sp']%10][y['sp']%10]+=1
hit=sum(Mt[t][t] for t in range(10))
print(f'  同尾率 {100*hit/len(pairs):.2f}%  随机 10.06%')
for t in range(10):
    tot=sum(Mt[t])
    print(f'  港尾{t}({tot:4d}期): ' + '  '.join(f'{t2}尾{100*Mt[t][t2]/tot:4.1f}%' for t2 in range(10)))
print()
print('=== 单押各路 / 各尾 的实测（全库 2463 期）===')
N=len(ao)
def ev(pool,label):
    h=sum(1 for x in ao if x['sp'] in pool)
    print(f'  {label:24s} {len(pool):2d}码 命中{100*h/N:5.2f}% 保本{len(pool)/47*100:5.2f}% 每期{47*h/N-len(pool):+.2f}')
for r in (1,2,0):
    ev({n for n in range(1,50) if n%3==r}, f'{r if r else 0}路全码')
    ev({n for n in range(1,50) if n%3==r and n%10 in (1,4,7)}, f'{r if r else 0}路 ∩ 尾147')
ev({n for n in range(1,50) if n%10 in (1,4,7)}, '纯尾 1/4/7 全码')
ev({n for n in range(1,50) if n%10 in (1,3,7)}, '尾 1/3/7')
ev(set(range(1,10))|{n for n in range(1,50) if n%3==1 and n%10 in (1,4,7)}, '01-09 + 147路∩尾147')

print()
print('=== 港肖 × 尾 组合押法 ===')
def g_full(z,x,y):  return set(n for n in range(1,50) if sx(n,y['date'])==z)
def g_147(z,x,y):   return set(n for n in range(1,50) if sx(n,y['date'])==z and n%10 in (1,4,7))
def g_sameTail(z,x,y):
    t=x['sp']%10
    return set(n for n in range(1,50) if sx(n,y['date'])==z and n%10==t)
for name,fn in (('港肖全码',g_full),('港肖 ∩ 尾147',g_147),('港肖 ∩ 港尾同尾',g_sameTail)):
    hit=0; tot=0; cnt=0
    for a,b,x,y in pairs:
        g=fn(a,x,y); tot+=len(g); cnt+=1
        if g and y['sp'] in g: hit+=1
    if tot and cnt:
        print('  %-18s 均%.2f码 命中%.2f%% 保本%.2f%% 每期%+.2f'%(name, tot/cnt, 100*hit/cnt, tot/cnt/47*100, 47*hit/cnt-tot/cnt))
