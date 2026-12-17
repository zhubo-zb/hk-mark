import json
from collections import Counter, defaultdict
from bisect import bisect_left
ao=[x for x in json.load(open('ao_draws.json')) if x['sp']]
hk=[x for x in json.load(open('hk_draws.json')) if x['sp']]
CNY={2020:'2020-01-25',2021:'2021-02-12',2022:'2022-02-01',2023:'2023-01-22',2024:'2024-02-10',2025:'2025-01-29',2026:'2026-02-17'}
ZY={2020:0,2021:1,2022:2,2023:3,2024:4,2025:5,2026:6}   # 鼠0 牛1 虎2 兔3 龙4 蛇5 马6
ZYN=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
def zyidx(d):
    y=int(d[:4])
    return ZY[y] if d>=CNY[y] else ZY[y-1]
def sx(n,d):
    return (zyidx(d)-(n-1)%12)%12

print('=== 检查生肖表（2026 马年）===')
for n in (1,2,12,13,23,49):
    print(f'  {n:02d} -> {ZYN[sx(n,"2026-12-01")]}')
print()
print('=== 一、澳彩特码 147/258/0369 路（mod 3）===')
c=Counter()
for x in ao: c[x['sp']%3]+=1
N=len(ao)
for r,lab in ((1,'147路'),(2,'258路'),(0,'0369路')):
    nm=lab; cnt=c[r]; need=sum(1 for n in range(1,50) if n%3==r)
    print(f'  {lab} {need}个码 开出{cnt}次 = {100*cnt/N:.2f}%  保本{need/47*100:.2f}%  每期{47*cnt/N-need:+.2f}')
print()
print('=== 二、港彩特码生肖 -> 澳彩下一期生肖 同肖率 ===')
pair=[]
prev_hk=None
hk_d=[x['date'] for x in hk]
for i,x in enumerate(hk):
    lo=bisect_left([a['date'] for a in ao],x['date'])
    hi=bisect_left([a['date'] for a in ao],hk[i+1]['date']) if i+1<len(hk) else len(ao)
    if hi<=lo: continue
    hs=sx(x['sp'],x['date'])
    for j in range(lo,hi):
        pair.append((hs, sx(ao[j]['sp'],ao[j]['date']), j==lo, x, ao[j]))
same=sum(1 for p in pair if p[0]==p[1])
base=Counter(p[1] for p in pair); n=len(pair)
print(f'  总 {n} 期  同肖 {same} = {100*same/n:.2f}%')
print(f'  随机基线(按实际生肖分布): {100*sum((base[b]/n)**2 for b in range(12)):.2f}%')
print()
print('  港生肖 -> 澳生肖 矩阵（行=港肖，列为澳肖，只列该行最多的 3 个）:')
M=[[0]*12 for _ in range(12)]
for a,b,_,_,_ in pair: M[a][b]+=1
for a in range(12):
    tot=sum(M[a])
    if tot<50: continue
    top=sorted(range(12), key=lambda b:-M[a][b])[:3]
    print(f'  港{ZYN[a]}肖({tot:4d}期): ' + '  '.join(f'{ZYN[b]}{100*M[a][b]/tot:5.1f}%' for b in top) + f'   同肖{100*M[a][a]/tot:5.1f}%')
print()
print('=== 三、港彩生肖 × 147/258/0369 路 组合 ===')
for r in (1,2,0):
    sub=[p for p in pair if p[4]['sp']%3==r]
    cc=sum(1 for p in sub if p[0]==p[1])
    print(f'  港肖命中且澳路={r}: {len(sub)}期 同肖{cc} {100*cc/len(sub):.2f}%')
print()
print('=== 四、港彩生肖 -> 澳彩下期，该生肖 4-5 个码全押的命中 ===')
hit=0; tot=0
for a,b,_,_,_ in pair:
    group=set(n for n in range(1,50) if sx(n,'2026-01-01')==-1)  # placeholder
for a,b,first,x,ax in pair:
    g=set(n for n in range(1,50) if sx(n,ax['date'])==a)
    tot+=len(g)
    if ax['sp'] in g: hit+=1
print(f'  押“港肖全码” 平均{tot/n:.2f}码 命中{100*hit/n:.2f}%  保本{tot/n/47*100:.2f}%  每期{47*hit/n-tot/n:+.2f}')
