import json,re
from collections import Counter
al=[x for x in json.load(open('ao_draws.json')) if x['sp']]
rec={r['k']:r['cd'] for r in json.load(open('stat13.json'))['rec']}
ao={int(x['period']):x['sp'] for x in al if x['date'].startswith('2026')}
idx={int(x['period']):i for i,x in enumerate(al) if x['date'].startswith('2026')}
t=open('mat_tail2.txt').read()
K={int(a):(int(b),int(c)) for a,b,c in re.findall(r'第(\d+)期\s*(\d)\s*(\d)', t)}
old=[x['sp'] for x in al if not x['date'].startswith('2026')]
tc=Counter(v%10 for v in old); n0=len(old)
TR={q:tc[q]/n0 for q in range(10)}
sub=[k for k in range(1,349) if k in K and k in ao and k in idx and idx[k] in rec]
print('可得期数', len(sub))
def pool(k): return [x for x in range(1,50) if x%10 not in K[k]]
def cut(k,c): return [x for x in c if x%10 not in K[k]], [x for x in c if x%10 in K[k]]
cutn=[len(cut(k,rec[idx[k]])[1]) for k in sub]
print(f'你的13码里平均 {sum(cutn)/len(cutn):.2f} 个落在被杀的两尾上（分布 {dict(Counter(cutn))}）')
print()
def run(name, filler):
    hist=Counter()
    for k in range(1,22): hist[ao.get(k,0)]+=1
    tot=0;hit=0;cnt=0;cur=0;lng=0
    for k in sub:
        c=rec[idx[k]]; keep,dead=cut(k,c)
        p=pool(k)
        g=filler(k,keep,p,hist,len(c))
        tot+=len(g); cnt+=1
        if ao[k] in g: hit+=1; cur=0
        else: cur+=1; lng=max(lng,cur)
        hist[ao[k]]+=1
    KK=tot/cnt
    print(f'  {name:32s} 均{KK:5.2f}码 命中{100*hit/cnt:5.2f}% 保本{KK/47*100:5.2f}% 每期{47*hit/cnt-KK:+.2f} 连错{lng}')

# 基线
run('原13码不换', lambda k,keep,p,h,n: list(rec[idx[k]]))
run('剪掉就完事（不补）', lambda k,keep,p,h,n: keep)
# 补法
def fill_hot(k,keep,p,h,n):
    cand=[x for x in p if x not in keep]
    return keep+sorted(cand,key=lambda x:(-h[x],x))[:n-len(keep)]
def fill_tail(k,keep,p,h,n):
    cand=[x for x in p if x not in keep]
    tails=sorted({x%10 for x in cand}, key=lambda q:(-TR[q],q))
    g=list(keep)
    for q in tails:
        g+= [x for x in cand if x%10==q and x not in g]
        if len(g)>=n: break
    return g[:n]
def fill_zero(k,keep,p,h,n):
    cand=[x for x in p if x not in keep]
    z=[x for x in cand if x<=9]
    rest=sorted([x for x in cand if x>9],key=lambda y:(-h[y],y))
    return (keep+z+rest)[:n]
def fill_near(k,keep,p,h,n):
    # 补“离已保留码最近的码”（同段优先）
    cand=[x for x in p if x not in keep]
    segs={}
    def seg(x): return min((x-1)//5,9)
    order=sorted(cand, key=lambda x:(min(abs(x-y) for y in keep) if keep else 0))
    return keep+order[:n-len(keep)]
run('剪掉 + 按池内热度补满13', fill_hot)
run('剪掉 + 按池内最热尾补满13', fill_tail)
run('剪掉 + 0头优先补满13', fill_zero)
run('剪掉 + 就近码补满13', fill_near)
print()
print('=== 只换被杀尾里的码，保持13码（同上，但统计换后是否开在换走的码上）===')
miss=0
for k in sub:
    c=rec[idx[k]]; keep,dead=cut(k,c); p=pool(k)
    g=fill_hot(k,keep,p,Counter(),len(c))
    if ao[k] in dead: miss+=1
print(f'  换走的码里真的开出: {miss}/{len(sub)} = {100*miss/len(sub):.2f}%  (即 84% 的时候换对了)')
