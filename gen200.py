import json,math
from collections import Counter
ao=json.load(open('ao_draws.json'));N=len(ao)
def mon(i):return int(ao[i]['date'][5:7])
def month_top(i,k,minhist=0):
    c=Counter(ao[j]['sp'] for j in range(i) if mon(j)==mon(i))
    if sum(c.values())<minhist: return None
    return set(sorted(range(1,50),key=lambda x:(-c.get(x,0),x))[:k])
def global_top(i,k):
    c=Counter(ao[j]['sp'] for j in range(i))
    return set(sorted(range(1,50),key=lambda x:(-c.get(x,0),x))[:k])

print(f"{'k':>3}{'该月版每期':>11}{'全局版每期':>11}{'差':>8}{'该月命中%':>10}{'保本%':>8}{'连错':>6}{'显著性z':>9}")
for k in (3,4,5,6,7,8,10):
    na=h=net=0;cur=mx=0;ng=netg=0
    for i in range(400,N):
        a=month_top(i,k); b=global_top(i,k)
        n=len(a)
        if ao[i]['sp'] in a: h+=1;net+=47-n;cur=0
        else: net-=n;cur+=1;mx=max(mx,cur)
        if ao[i]['sp'] in b: netg+=47-k
        else: netg-=k
    t=N-400;p=h/t;base=k/47
    z=(p-base)/math.sqrt(base*(1-base)/t)
    print(f"{k:>3}{net/t:>+11.2f}{netg/t:>+11.2f}{net/t-netg/t:>+8.2f}{100*p:>10.2f}{100*base:>8.2f}{mx:>6}{z:>9.2f}")

# 配对：同一期 该月版 vs 全局版 是否命中一致
print("\n配对差异（k=7）：")
both=none=m_o=g_o=0
for i in range(400,N):
    a=month_top(i,7);b=global_top(i,7);hit=ao[i]['sp']
    x=hit in a;y=hit in b
    if x and y: both+=1
    elif x and not y: m_o+=1
    elif y and not x: g_o+=1
    else: none+=1
print(f"  两者都中 {both}｜只该月版中 {m_o}｜只全局版中 {g_o}｜都没中 {none}")
print(f"  该月版独有优势 {m_o-g_o} 次，z≈{(m_o-g_o)/math.sqrt(m_o+g_o):.2f}")

# 最少历史约束
print("\n要求该月至少有 minhist 期历史（k=7）：")
for mh in (0,30,60,120):
    na=h=net=0;cur=mx=0;t=0
    for i in range(400,N):
        a=month_top(i,7,mh)
        if a is None: continue
        t+=1
        if ao[i]['sp'] in a: h+=1;net+=47-7;cur=0
        else: net-=7;cur+=1;mx=max(mx,cur)
    print(f"  minhist={mh:<4} 期数{t:<5} 命中{100*h/t:>6.2f}% 每期{net/t:>+6.2f} 连错{mx}")

# 12月历史热榜 + 349
print("\n12月（200期）热度榜：")
c=Counter(ao[j]['sp'] for j in range(N) if mon(j)==12)
print("  "+' '.join(f'{k:02d}:{v}' for k,v in c.most_common(15)))
print("  最冷10个: "+' '.join(f'{x:02d}:{c.get(x,0)}' for x in sorted(range(1,50),key=lambda x:c.get(x,0))[:10]))

# 各月前7码（完整表给用户）
print("\n各月历史最热 7 码：")
for m in range(1,13):
    c=Counter(ao[j]['sp'] for j in range(N) if mon(j)==m)
    top=[k for k,v in c.most_common(7)]
    print(f"  {m:>2}月: "+' '.join(f'{x:02d}' for x in top)+f"   (次数{'/'.join(str(c[x]) for x in top)})")
