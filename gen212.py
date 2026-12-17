import json,math
from collections import Counter,defaultdict
import numpy as np
from scipy.stats import chi2_contingency
ao=json.load(open('ao_draws.json'));N=len(ao)
BO={}
for n in [1,2,7,8,12,13,18,19,23,24,29,30,34,35,40,45,46]: BO[n]='红'
for n in [3,4,9,10,14,15,20,25,26,31,36,37,41,42,47,48]: BO[n]='蓝'
for n in [5,6,11,16,17,21,22,27,28,32,33,38,39,43,44,49]: BO[n]='绿'
W=['红','蓝','绿'];sp=[x['sp'] for x in ao];bw=[BO[x] for x in sp]
SZ={'红':17,'蓝':16,'绿':16}
print("=== 波 × 尾（30格）===")
tab=np.zeros((3,10))
for x in sp: tab[W.index(BO[x]),x%10]+=1
chi,p,df,_=chi2_contingency(tab)
print(f"卡方={chi:.2f} df={df} p={p:.4f}")
print(f"{'波':<4}"+"".join(f"{t:>8}" for t in range(10)))
for i,w in enumerate(W):
    row=tab[i]/tab[i].sum()*100
    print(f"{w:<4}"+"".join(f"{v:>7.2f}%" for v in row))
print("\n  每格 实际/期望 偏离:")
base=tab.sum(1,keepdims=True)*tab.sum(0,keepdims=True)/tab.sum()
mx=[]
for i,w in enumerate(W):
    for t in range(10):
        z=(tab[i,t]-base[i,t])/math.sqrt(base[i,t]*(1-tab.sum(1)[i]/tab.sum()))
        mx.append((abs(z),z,w,t,int(tab[i,t]),int(base[i,t])))
mx.sort(reverse=True)
for a,z,w,t,o,e in mx[:8]:
    print(f"  {w}+尾{t}: 实际{o} 期望{e:.1f} z={z:+.2f}")
print("\n=== 波 × 头（15格）===")
tab2=np.zeros((3,5))
for x in sp: tab2[W.index(BO[x]),x//10]+=1
chi2,p2,df2,_=chi2_contingency(tab2)
print(f"卡方={chi2:.2f} df={df2} p={p2:.4f}")
for i,w in enumerate(W):
    print(f"  {w}: "+" ".join(f"头{j}{100*tab2[i,j]/tab2[i].sum():5.1f}%" for j in range(5)))
# 策略 walk-forward
print("\n=== 押波策略 walk-forward（全样本）===")
def run(name,pool_fn,idxs):
    t=h=net=0;cur=mx=0
    for i in idxs:
        pool=pool_fn(i);n=len(pool)
        if n==0: continue
        hit=sp[i] in pool
        net+=(47-n) if hit else -n;t+=1;h+=hit
        if hit: cur=0
        else: cur+=1;mx=max(mx,cur)
    if t==0: return
    avg=sum(len(pool_fn(i)) for i in idxs)/t
    print(f"{name:<34}{t:>5}{h:>6}{100*h/t:>8.2f}{100*avg/47:>8.2f}{net/t:>+8.2f}{net:>+7d}{mx:>5}")
def BW(w): return {n for n in range(1,50) if BO[n]==w}
ALL=[i for i in range(60,N)]
print(f"{'策略':<34}{'期数':>5}{'命中':>6}{'命中%':>8}{'保本%':>8}{'每期':>8}{'净':>7}{'连错':>5}")
for w in W:
    run(f"固定押1波[{w}]17码", lambda i,w=w:BW(w), ALL)
for w in W:
    run(f"固定杀1波[{w}]押33码", lambda i,w=w:set(range(1,50))-BW(w), ALL)
def recent(i,k=10):
    c=Counter(bw[i-k:i])
    hot=max(W,key=lambda w:c[w]);cold=min(W,key=lambda w:c[w])
    return hot,cold
run("押近10期最热1波", lambda i:BW(recent(i)[0]), ALL)
run("押近10期最冷1波", lambda i:BW(recent(i)[1]), ALL)
run("杀近10期最热1波", lambda i:set(range(1,50))-BW(recent(i)[0]), ALL)
run("杀近10期最冷1波", lambda i:set(range(1,50))-BW(recent(i)[1]), ALL)
run("押上期同波", lambda i:BW(bw[i-1]), ALL)
run("杀上期同波", lambda i:set(range(1,50))-BW(bw[i-1]), ALL)
def last2(i):
    if bw[i-1]==bw[i-2]: return bw[i-1]
    return None
def pool_l2(i):
    w=last2(i); return BW(w) if w else set()
def pool_l2k(i):
    w=last2(i); return (set(range(1,50))-BW(w)) if w else set()
run("上两期同波→押该波", pool_l2, [i for i in ALL if last2(i)])
run("上两期同波→杀该波", pool_l2k, [i for i in ALL if last2(i)])
print("\n=== 2026 年 ===")
A26=[i for i in range(N) if ao[i]['date'].startswith('2026')]
print(f"{'策略':<34}{'期数':>5}{'命中':>6}{'命中%':>8}{'保本%':>8}{'每期':>8}{'净':>7}{'连错':>5}")
run("固定押红波", lambda i:BW('红'), A26)
run("固定杀蓝波", lambda i:set(range(1,50))-BW('蓝'), A26)
run("押近10期最热1波", lambda i:BW(recent(i)[0]), A26)
run("押近10期最冷1波", lambda i:BW(recent(i)[1]), A26)
