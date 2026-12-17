import json
from collections import Counter
ao=[x for x in json.load(open('ao_draws.json')) if x['sp']]
rec=json.load(open('stat13.json'))['rec']
def H(v): return v//10
HD={0:list(range(1,10)),1:list(range(10,20)),2:list(range(20,30)),3:list(range(30,40)),4:list(range(40,50))}
Z=HD[0]

def stat(seq,label):
    n=len(seq); h=sum(1 for v in seq if v[0]); K=sum(v[1] for v in seq)
    net=h*47-K; cur=0;lng=0;runs=[]
    for v in seq:
        if v[0]:
            if cur: runs.append(cur)
            cur=0
        else:
            cur+=1; lng=max(lng,cur)
    if cur: runs.append(cur)
    print(f'  {label:40s} {n}期 均码{K/n:5.2f} 命中{100*h/n:5.2f}% 保本{K/n/47*100:5.2f}% 净{net:+6d} 每期{net/n:+.2f} 月{net/n*30:+.0f} 连错{lng} ≥8:{sum(1 for r in runs if r>=8)}')

print('=== 上期4头那 345 期，换成不同头组合 ===')
s4=[x for x in rec if H(ao[x['k']-1]['sp'])==4]
for name,hs in (('0头(9码)',[(0)]),('2头(10码)',[(2)]),('0+2头(19码)',[(0),(2)]),('0+4头(19码)',[(0),(4)]),('0+2+4头(29码)',[(0),(2),(4)]),('0+1+2+4(39码)',[(0),(1),(2),(4)])):
    pool=set()
    for hh in hs: pool |= set(HD[hh])
    hh=sum(1 for x in s4 if ao[x['k']]['sp'] in pool)
    net=47*hh-len(pool)*len(s4)
    cur=0;lng=0
    for x in s4:
        if ao[x['k']]['sp'] in pool: cur=0
        else: cur+=1; lng=max(lng,cur)
    print(f'  {name:18s} 命中{100*hh/len(s4):5.2f}% 保本{len(pool)/47*100:5.2f}% 净{net:+5d} 每期{net/len(s4):+.2f} 连错{lng}')
print()
print('=== 全 1600 期，规则：上期4头→押上述组合，其余期原 13 码 ===')
for name,hs in (('0头(9码)',[(0)]),('2头(10码)',[(2)]),('0+2头(19码)',[(0),(2)]),('0+4头(19码)',[(0),(4)]) ):
    pool=set()
    for hh in hs: pool |= set(HD[hh])
    seq=[]
    for x in rec:
        p = pool if H(ao[x['k']-1]['sp'])==4 else set(x['cd'])
        seq.append((ao[x['k']]['sp'] in p, len(p)))
    stat(seq,name)
print()
print('=== 叠加：上期3头也拉满 0 头 ===')
for name,hs in (('4头→0头, 3头→0头码9',[(0)]),('4头→0+2头, 3头→0头码9',[(0),(2)])):
    pool=set()
    for hh in hs: pool |= set(HD[hh])
    seq=[]
    for x in rec:
        k=x['k']; prev=H(ao[k-1]['sp']); cd=list(x['cd'])
        if prev==4: p=pool
        elif prev==3:
            inside=[c for c in cd if c<10]; extra=[c for c in Z if c not in inside]
            zc=(inside+extra)[:9]; p=set(zc+[c for c in cd if c not in zc][:4])
        else: p=set(cd)
        seq.append((ao[k]['sp'] in p, len(p)))
    stat(seq,name)
