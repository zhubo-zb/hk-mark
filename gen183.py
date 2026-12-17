import json,re
from collections import Counter
al=[x for x in json.load(open('ao_draws.json')) if x['sp']]
rec={r['k']:r['cd'] for r in json.load(open('stat13.json'))['rec']}
ao={int(x['period']):x['sp'] for x in al if x['date'].startswith('2026')}
idx={int(x['period']):i for i,x in enumerate(al) if x['date'].startswith('2026')}
t=open('mat_tail2.txt').read()
K={int(a):(int(b),int(c)) for a,b,c in re.findall(r'第(\d+)期\s*(\d)\s*(\d)', t)}
sub=[k for k in range(1,349) if k in K and k in ao and k in idx and idx[k] in rec]
print('期数', len(sub))

# ---- 构造 38 码池：用 2020-2025 全库频次取前 38（样本外，不含 2026）----
old=[x['sp'] for x in al if not x['date'].startswith('2026')]
c38=Counter(old)
pool38=set(sorted(range(1,50), key=lambda x:-c38[x])[:38])
cov=sum(c38[x] for x in pool38)/len(old)
print(f'2020-2025 最热38码池: 覆盖 {100*cov:.2f}%  保本 {38/47*100:.2f}%  每期 {47*cov/100-38:+.2f}')
print('  池内最冷3:', sorted(pool38, key=lambda x:c38[x])[:3], '  池外最热3:', sorted(set(range(1,50))-pool38, key=lambda x:-c38[x])[:3])

def stat(name, gf, base=13):
    tot=0;hit=0;cur=0;lng=0
    for k in sub:
        g=gf(k); tot+=len(g); hit+=(ao[k] in g)
        if ao[k] in g: cur=0
        else: cur+=1; lng=max(lng,cur)
    KK=tot/len(sub)
    print(f'  {name:36s} 均{KK:5.2f}码 命中{100*hit/len(sub):5.2f}% 保本{KK/47*100:5.2f}% 每期{47*hit/len(sub)-KK:+.2f} 连错{lng}')

print()
print('=== 1. 38 码池本身 ===')
stat('38码池全押', lambda k: sorted(pool38))
print()
print('=== 2. 38 码池 + 杀2尾（取交集）===')
def p38_kill(k): return [x for x in pool38 if x%10 not in K[k]]
stat('38码池 ∩ 杀尾池', p38_kill)
print()
print('=== 3. 从 38 码池里挑 13 码 ===')
hist=Counter()
for k in range(1,22): hist[ao.get(k,0)]+=1
def mk(fn):
    def g(k):
        p=sorted(pool38)
        return fn(p,hist,k)
    return g
stat('池内按历史热度取13', mk(lambda p,h,k: sorted(p,key=lambda x:(-h[x],x))[:13]))
stat('池内0头优先取13', mk(lambda p,h,k: ([x for x in sorted(p) if x<=9]+sorted([x for x in sorted(p) if x>9],key=lambda y:(-h[y],y)))[:13]))
stat('池内0头优先取13(无热度)', mk(lambda p,h,k: sorted(p)[:13]))
print()
print('=== 4. 你的 13 码 vs 38 码池 ===')
def c13(k): return list(rec[idx[k]])
stat('你的原13码', c13)
stat('13码 ∩ 38码池', lambda k: [x for x in rec[idx[k]] if x in pool38])
def inter13(k):
    g=[x for x in rec[idx[k]] if x in pool38 and x%10 not in K[k]]
    cand=[x for x in sorted(pool38) if x%10 not in K[k] and x not in g]
    return (g+cand)[:13]
stat('13码∩38码∩杀尾，再补满13', inter13)
print()
print('=== 5. 38码池里挑 13：三种组合 ===')
stat('38码∩杀尾 里按热度取13', mk(lambda p,h,k: sorted([x for x in p if x%10 not in K[k]], key=lambda x:(-h[x],x))[:13]))
stat('38码∩杀尾 里0头优先13', mk(lambda p,h,k: ([x for x in p if x%10 not in K[k] and x<=9]+sorted([x for x in p if x%10 not in K[k] and x>9],key=lambda y:(-h[y],y)))[:13]))
print()
print('=== 6. 池子大小敏感度：最热 N 码池 ===')
for N in (30,34,36,38,40,42,44):
    pl=set(sorted(range(1,50), key=lambda x:-c38[x])[:N])
    cov2=sum(c38[x] for x in pl)/len(old)
    h=sum(1 for k in sub if ao[k] in pl)
    print(f'  最热{N}码池: 覆盖{100*cov2:.2f}% 实际2026命中{100*h/len(sub):5.2f}% 保本{N/47*100:5.2f}% 每期{47*h/len(sub)-N:+.2f}')
