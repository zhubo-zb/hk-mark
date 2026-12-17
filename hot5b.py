# -*- coding: utf-8 -*-
"""把「近 5 期热」用对位置：tiebreak / 硬过滤 / 加权评分"""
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
for r in recs:
    r["zy"]=zy(r["d"]); r["z"]=zod(r["num"],r["zy"])
N=len(recs)
def fq(t,w):
    c=Counter(r["z"] for r in recs[max(0,t-w):t]); return {z:c[z] for z in ALL}
def numof(g,y):
    b=BM[y]; return sum(5 if z==b else 4 for z in g)

def cold6(t, tie="ix"):
    c=fq(t,10); b=BM[recs[t]["zy"]]; f5=fq(t,5)
    key={"ix":lambda z:(c[z],IX[z]),
         "f5":lambda z:(c[z],f5[z],IX[z]),
         "f5rev":lambda z:(c[z],-f5[z],IX[z])}[tie]
    o=sorted(ALL,key=key)
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    return g

def run(fn,tag):
    ok=0; nc=0.0; n=0
    for t in range(10,N):
        g=fn(t); y=recs[t]["zy"]
        ok+= (recs[t]["z"] in set(g)); nc+=numof(g,y); n+=1
    print("  %-26s 命中 %5.2f%%   均码 %5.2f   余量 %+5.3f"%(tag,ok/n*100,nc/n,ok/n*100-nc/n/48*100))
    return ok/n*100

print("=== A. cold6 换 tiebreak ===")
a=run(lambda t:cold6(t,"ix"),"基准：平局按生肖固定序")
b=run(lambda t:cold6(t,"f5"),"平局时「近5期少」优先")
c=run(lambda t:cold6(t,"f5rev"),"平局时「近5期多」优先")
print("  → 改 tiebreak: %+.2f / %+.2f 点"%(b-a,c-a))

print()
print("=== B. 硬过滤：近 5 期出现 ≥2 次的肖不押 ===")
def hard(t):
    c=fq(t,10); f5=fq(t,5); b=BM[recs[t]["zy"]]
    pool=[z for z in sorted(ALL,key=lambda z:(c[z],IX[z])) if f5[z]<2]
    g=[x for x in pool if x!=b][:6]
    if b not in g and f5[b]<2: g=g[:5]+[b]
    elif b not in g:
        g=[x for x in sorted(ALL,key=lambda z:(c[z],IX[z])) if x!=b][:6]
        if b not in g: g=g[:5]+[b]
    return g
d=run(hard,"≥2 次不押")
print("  → %+.2f 点"%(d-a))

print()
print("=== C. 加权评分：score = 10期频次*a + 5期频次*b，取 score 最小 6 肖 ===")
for aw,bw in [(1,0),(1,0.5),(1,1),(1,1.5),(1,2),(1,3),(2,3),(1,4)]:
    def mk(aw=aw,bw=bw):
        def fn(t):
            c=fq(t,10); f5=fq(t,5); b=BM[recs[t]["zy"]]
            sc={z:aw*c[z]+bw*f5[z] for z in ALL}
            o=sorted(ALL,key=lambda z:(sc[z],IX[z]))
            g=[x for x in o if x!=b][:6]
            if b not in g: g=g[:5]+[b]
            return g
        return fn
    run(mk(),"10期×%g + 5期×%g"%(aw,bw))
