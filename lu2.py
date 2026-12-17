# -*- coding: utf-8 -*-
import json
from collections import Counter, defaultdict
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
te=[int(r["ns"]) for r in ao]; N=len(te)
R0=[x%3 for x in te]; T0=[x%10%3 for x in te]
def hot(c,k=13): return sorted(c,key=lambda x:(-c[x],x))[:k]
names=["L1_押0路全16码","L2_0路最热13","L3_某路连5期未出押该路13","L4_某路连10期未出押全路",
"L5_上期路的下一路13","L6_0路+热尾交集13","L7_路配比131","L8_尾0路热13","L9_近30期冷路13",
"L10_三路各4+1","B0_w120热尾基准"]
hit={k:0 for k in names}; hitn={k:0 for k in names}; n=0
cnt=Counter(); zc=Counter(); miss={r:0 for r in (0,1,2)}; zmiss={r:0 for r in (0,1,2)}
tailsall=Counter()
for i in range(201,N):
    x=te[i]; prev=te[i-1]
    allc=Counter(te[:i]); wgc=Counter(te[max(0,i-120):i])
    def wt(c,k=3):
        tc={t:(sum(c[v] for v in (10,20,30,40)) if t==0 else sum(c[v] for v in range(t,50,10))) for t in range(10)}
        return sorted(range(10),key=lambda t:(-tc[t],t))[:k]
    t120=wt(wgc,3); tier={t:j for j,t in enumerate(t120)}
    base=sorted(sorted(range(1,50),key=lambda v:(tier.get(v%10,99),-allc[v],v))[:13])
    z0=[v for v in range(1,50) if v%3==0]; z1=[v for v in range(1,50) if v%3==1]; z2=[v for v in range(1,50) if v%3==2]
    Z={0:z0,1:z1,2:z2}
    n+=1
    hit["B0_w120热尾基准"]+= (x in base)
    # L1
    hit["L1_押0路全16码"]+= (x%3==0); hitn["L1_押0路全16码"]+=16
    # L2
    p=sorted(hot(Counter({v:allc[v] for v in z0}),13))
    hit["L2_0路最热13"]+= (x in p); hitn["L2_0路最热13"]+=13
    # L3 路连5期未出
    cand=[r for r in (0,1,2) if miss[r]>=5]
    if cand:
        r=max(cand,key=lambda r:miss[r])
        p=sorted(hot(Counter({v:allc[v] for v in Z[r]}),13))
        hit["L3_某路连5期未出押该路13"]+=(x in p); hitn["L3_某路连5期未出押该路13"]+=13
    else:
        hit["L3_某路连5期未出押该路13"]+=(x in base); hitn["L3_某路连5期未出押该路13"]+=13
    # L4 连10期未出押全路（码数=16/17）
    c10=[r for r in (0,1,2) if miss[r]>=10]
    if c10:
        r=max(c10,key=lambda r:miss[r])
        hit["L4_某路连10期未出押全路"]+=(x%3==r); hitn["L4_某路连10期未出押全路"]+=len(Z[r])
    else:
        hit["L4_某路连10期未出押全路"]+=(x in base); hitn["L4_某路连10期未出押全路"]+=13
    # L5 上期路最常见后继
    tr=defaultdict(Counter)
    for j in range(max(1,i-300),i): tr[R0[j-1]][R0[j]]+=1
    nxt=max((0,1,2),key=lambda b:tr[prev%3][b]) if tr[prev%3] else prev%3
    p=sorted(hot(Counter({v:allc[v] for v in Z[nxt]}),13))
    hit["L5_上期路的下一路13"]+=(x in p); hitn["L5_上期路的下一路13"]+=13
    # L6 0路 + 热尾交集
    tw=set(t120); inter=[v for v in z0 if v%10 in tw]
    p=sorted(sorted(inter,key=lambda v:(-allc[v],v))[:13])
    if len(p)<13:
        rest=[v for v in base if v not in p]
        p=sorted(p+rest[:13-len(p)])
    hit["L6_0路+热尾交集13"]+=(x in p); hitn["L6_0路+热尾交集13"]+=13
    # L7 配比 5/4/4
    p=[]
    for r,k in ((0,5),(1,4),(2,4)):
        p+=hot(Counter({v:allc[v] for v in Z[r]}),k)
    p=sorted(p)
    hit["L7_路配比131"]+=(x in p); hitn["L7_路配比131"]+=13
    # L8 尾0路（尾0,3,6,9）最热13
    tails0=[t for t in range(10) if t%3==0]
    c0=Counter({v:allc[v] for v in range(1,50) if v%10 in tails0})
    p=sorted(hot(c0,13))
    hit["L8_尾0路热13"]+=(x in p); hitn["L8_尾0路热13"]+=13
    # L9 近30期最冷路
    seg=[te[j] for j in range(max(0,i-30),i)]
    cs={r:sum(1 for v in seg if v%3==r) for r in (0,1,2)}
    r=min(cs,key=lambda r:cs[r])
    p=sorted(hot(Counter({v:allc[v] for v in Z[r]}),13))
    hit["L9_近30期冷路13"]+=(x in p); hitn["L9_近30期冷路13"]+=13
    # L10 三路各4+1
    p=[]
    for r,k in ((0,5),(1,4),(2,4)): p+=hot(Counter({v:allc[v] for v in Z[r]}),k)
    p=sorted(p)
    hit["L10_三路各4+1"]+=(x in p); hitn["L10_三路各4+1"]+=13
    # 更新
    cnt[x]+=1
    for r in (0,1,2):
        if x%3==r: miss[r]=0
        else: miss[r]+=1
# 输出：13码类看命中率，全路类看相对平衡线
print(f"{'规则':26s} {'命中率':>7} {'均码':>6} {'每元':>7}")
rows=[]
for k in names:
    if hitn[k]==0: continue
    rate=hit[k]/hitn[k]*100 if k.startswith(("L1","L4")) else hit[k]/n*100
    # 统一用每期命中率
    rate=hit[k]/n*100
    avg=hitn[k]/n
    per=rate-avg/46*100
    rows.append((per,rate,k,avg))
for per,rate,k,avg in sorted(rows,reverse=True):
    print(f"{k:26s} {rate:6.2f}% {avg:6.1f} {per:+6.2f}%")
print("n",n)
