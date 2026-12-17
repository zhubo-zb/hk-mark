# -*- coding: utf-8 -*-
"""为什么硬过滤是 0 变化：cold6 里根本没有热肖。交叉表找原因。"""
import json
from collections import Counter
CNY={2019:'2019-02-05',2020:'2020-01-25',2021:'2021-02-12',2022:'2022-02-01',
     2023:'2023-01-22',2024:'2024-02-10',2025:'2025-01-29',2026:'2026-02-17',2027:'2027-02-06'}
def zy(d):
    y=int(d[:4]); c=CNY.get(y)
    return y-1 if (c and d<c) else y
Z26=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def off(y): return ((2026-y)%12+12)%12
def zod(n,y): return Z26[((n-1)%12+off(y))%12]
BM={2019:'猪',2020:'鼠',2021:'牛',2022:'虎',2023:'兔',2024:'龙',2025:'蛇',2026:'马'}
IX={z:i for i,z in enumerate(['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪'])}
ALL=list(IX)
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(d=r["lotteryDate"],num=int(r["numberList"][6]["number"])) for r in ao]
for r in recs: r["zy"]=zy(r["d"]); r["z"]=zod(r["num"],r["zy"])
N=len(recs)
def fq(t,w):
    c=Counter(r["z"] for r in recs[max(0,t-w):t]); return {z:c[z] for z in ALL}
def cold6(t):
    c=fq(t,10); b=BM[recs[t]["zy"]]
    o=sorted(ALL,key=lambda x:(c[x],IX[x]))
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    return g

print("=== 一、cold6 这 6 个肖，各自近 5 期出现几次 ===")
cnt=Counter()
for t in range(10,N):
    g=cold6(t); f5=fq(t,5)
    for z in g: cnt[f5[z]]+=1
tot=sum(cnt.values())
for k in sorted(cnt):
    print("   近5期 %d 次：%6d 个位  %5.2f%%"%(k,cnt[k],cnt[k]/tot*100))
print("   → 近5期出现 ≥2 次的比例：%.2f%%（每期平均 %.2f 个）"%(
    (cnt[2]+cnt[3]+cnt[4]+cnt[5])/tot*100,(cnt[2]+cnt[3]+cnt[4]+cnt[5])/ (N-10)))

print()
print("=== 二、交叉表：10 期频次 × 5 期频次 → 下期开出率 ===")
tab={}
for t in range(10,N):
    f10=fq(t,10); f5=fq(t,5); b=BM[recs[t]["zy"]]; cur=recs[t]["z"]
    for z in ALL:
        key=(f10[z],f5[z])
        d=tab.setdefault(key,[0,0.0,0])
        d[0]+= (1 if cur==z else 0)
        d[1]+= (5 if z==b else 4)/49
        d[2]+= 1
print(" 10期 5期   样本    实际     期望     差")
for key in sorted(tab):
    h,e,n=tab[key]
    if n<150: continue
    print("  %2d   %d   %5d  %5.2f%%  %5.2f%%  %+5.2f"%(
        key[0],key[1],n,h/n*100,e/n*100,(h-e)/n*100))

print()
print("=== 三、押「最热 6 肖」时，把近 5 期 ≥2 次的剔掉，能不能救 ===")
def hot6(t):
    f5=fq(t,5); b=BM[recs[t]["zy"]]
    o=sorted(ALL,key=lambda z:(-f5[z],IX[z]))
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    return g
def hot6_fix(t):
    f5=fq(t,5); f10=fq(t,10); b=BM[recs[t]["zy"]]
    o=[z for z in sorted(ALL,key=lambda z:(-f5[z],IX[z])) if f5[z]<2]
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    return g
for tag,fn in [("最热6肖（原）",hot6),("最热6肖 − 剔≥2次",hot6_fix),
               ("最热6肖 − 剔≥2次、用10期冷补",lambda t: hot6_fix(t))]:
    ok=0;n=0
    for t in range(10,N):
        ok+= (recs[t]["z"] in set(fn(t))); n+=1
    print("   %-28s %5.2f%%"%(tag,ok/n*100))
