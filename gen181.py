import json,re
from collections import Counter
al=[x for x in json.load(open('ao_draws.json')) if x['sp']]
rec={r['k']:r['cd'] for r in json.load(open('stat13.json'))['rec']}
ao={int(x['period']):x['sp'] for x in al if x['date'].startswith('2026')}
idx={int(x['period']):i for i,x in enumerate(al) if x['date'].startswith('2026')}
t=open('mat_tail2.txt').read()
K={int(a):(int(b),int(c)) for a,b,c in re.findall(r'第(\d+)期\s*(\d)\s*(\d)', t)}
ks=[k for k in range(1,349) if k in K and k in ao]
def pool(k): return [x for x in range(1,50) if x%10 not in K[k]]

print('=== 杀2尾剩39码，再在池子里挑 ===')
def run(name, chooser, start=21):
    hist=Counter()
    tot=0;hit=0;cnt=0;cur=0;lng=0
    # 先用前 20 期预热频次
    for k in ks[:start]:
        hist[ao[k]]+=1
    for k in ks[start:]:
        p=pool(k)
        g=chooser(k,p,hist)
        tot+=len(g); cnt+=1
        if ao[k] in g:
            hit+=1; cur=0
        else:
            cur+=1; lng=max(lng,cur)
        hist[ao[k]]+=1
    if cnt:
        KK=tot/cnt
        print(f'  {name:34s} 均{KK:5.2f}码 命中{100*hit/cnt:5.2f}% 保本{KK/47*100:5.2f}% 每期{47*hit/cnt-KK:+.2f} 连错{lng}')

def hot(p,h,n):
    return sorted(p,key=lambda x:(-h[x],x))[:n]
def zero_then_hot(p,h,n):
    z=[x for x in p if x<=9]
    rest=sorted([x for x in p if x>9],key=lambda y:(-h[y],y))
    return (z+rest)[:n]
def hot_tails(p,h,cnt,rev=False):
    tails=sorted({x%10 for x in p}, key=lambda t:((1 if rev else -1)*sum(h[y] for y in range(1,50) if y%10==t and y in p),t))
    sel=set(tails[:cnt])
    return [x for x in p if x%10 in sel]

run('池内按历史热度取13', lambda k,p,h: hot(p,h,13))
run('池内按历史热度取10', lambda k,p,h: hot(p,h,10))
run('池内0头9码+热度补到13', lambda k,p,h: zero_then_hot(p,h,13))
run('池内0头9码+热度补到11', lambda k,p,h: zero_then_hot(p,h,11))
run('池内8尾挑最热3尾', lambda k,p,h: hot_tails(p,h,3))
run('池内8尾挑最热4尾', lambda k,p,h: hot_tails(p,h,4))
run('池内8尾挑最热2尾', lambda k,p,h: hot_tails(p,h,2))
run('池内8尾挑最冷2尾', lambda k,p,h: hot_tails(p,h,2,rev=True))
print()
print('=== 参照：同样截至 2026 的 39 码池直接全押 ===')
tot=sum(len(pool(k)) for k in ks); hit=sum(1 for k in ks if ao[k] in pool(k))
print(f'  全押池 均{tot/len(ks):.2f}码 命中{100*hit/len(ks):.2f}% 保本{tot/len(ks)/47*100:.2f}% 每期{47*hit/len(ks)-tot/len(ks):+.2f} 净{47*hit-tot:+.0f}')
