import json,math
from collections import Counter,defaultdict
ao=json.load(open('ao_draws.json'));N=len(ao)
def mon(i):return int(ao[i]['date'][5:7])

# 1. 描述统计：各月特码分布
byM=defaultdict(Counter)
for i in range(N): byM[mon(i)][ao[i]['sp']]+=1
print("各月特码热度前8（跨7年，每月份约200期，平均每号4次）：")
for m in range(1,13):
    c=byM[m]; tot=sum(c.values())
    top=c.most_common(8)
    print(f"  {m:>2}月({tot}期) "+' '.join(f'{k:02d}:{v}' for k,v in top))
    cold=[k for k in range(1,50) if c.get(k,0)==0]
    print(f"        从没开过的号({len(cold)}个): "+' '.join(f'{x:02d}' for x in cold[:15]))

# 2. 卡方：12月 × 49号 是否有结构（格子太小，仅参考）
import numpy as np
obs=np.zeros((12,49))
for m in range(1,13):
    for k in range(1,50): obs[m-1,k-1]=byM[m].get(k,0)
exp=obs.sum(axis=1,keepdims=True)/49
chi2=((obs-exp)**2/exp).sum()
print(f"\n卡方 chi2={chi2:.1f}  df={(12-1)*(49-1)}  临界(0.05)≈{(11*48)+1.645*math.sqrt(2*11*48):.0f}  每格均值 {obs.sum()/588:.2f}")

# 3. walk-forward：该月历史最热N码
print(f"\n{'方案':<26}{'均码':>6}{'命中%':>8}{'保本%':>8}{'每期':>8}{'净':>8}{'连错':>6}")
def mono(i): return mon(i)
def walk(name, pickfn, start=400):
    na=h=net=0;cur=mx=0
    for i in range(start,N):
        s=pickfn(i);n=len(s);na+=n
        if ao[i]['sp'] in s: h+=1;net+=47-n;cur=0
        else: net-=n;cur+=1;mx=max(mx,cur)
    t=N-start;avg=na/t
    print(f"{name:<26}{avg:>6.2f}{100*h/t:>8.2f}{100*avg/47:>8.2f}{net/t:>+8.2f}{net:>+8d}{mx:>6}")

def month_top(i,k):
    c=Counter(ao[j]['sp'] for j in range(i) if mon(j)==mon(i))
    return set(sorted(range(1,50),key=lambda x:(-c.get(x,0),x))[:k])
def global_top(i,k):
    c=Counter(ao[j]['sp'] for j in range(i))
    return set(sorted(range(1,50),key=lambda x:(-c.get(x,0),x))[:k])
def month_cold(i,k):
    c=Counter(ao[j]['sp'] for j in range(i) if mon(j)==mon(i))
    return set(sorted(range(1,50),key=lambda x:(c.get(x,0),x))[:k])

for k in (7,10,13):
    walk(f"该月历史最热{k}码", lambda i,k=k:month_top(i,k))
    walk(f"全局历史最热{k}码(对照)", lambda i,k=k:global_top(i,k))
walk("该月历史最冷13码", lambda i:month_cold(i,13))
