# -*- coding: utf-8 -*-
import json
from collections import Counter, defaultdict
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IX={x:i for i,x in enumerate(ALL)}
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(d=r["lotteryDate"],y=int(r["year"]),p=int(r["period"]),
           te=r["numberList"][6]["shengXiao"],num=r["numberList"][6]["number"]) for r in ao]
N=len(recs)
def cnt(t,fk=10):
    c=Counter()
    for r in recs[:t][-fk:]: c[r["te"]]+=1
    return c
def hot2(t):
    b=BM[recs[t]["y"]];c=cnt(t)
    o=sorted(ALL,key=lambda x:(c[x],IX[x]))
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    hot=sorted(g,key=lambda x:(-c[x],IX[x]))[:2]
    pool=[x for x in sorted(ALL,key=lambda x:(c[x],IX[x])) if x not in g]
    return [x for x in g if x not in hot]+pool[:2]
def patchpool(t,g):
    c=cnt(t)
    return [x for x in sorted(ALL,key=lambda x:(c[x],IX[x])) if x not in g], c
groups=[i for i in range(200,N-1,2)]
B=[i for i in groups if recs[i]["te"] not in set(hot2(i))]
print("B 分支 %d 组（第1期没中）" % len(B))
print()

base=0; p1=0; p2=0; p3=0; miss=0
detail=[]
for i in B:
    t=i+1
    g6=hot2(t); pool,c=patchpool(t,g6)
    g9=g6+pool[:3]
    tt=recs[t]["te"]
    if tt in g6: base+=1; pos=0
    elif tt==pool[0]: p1+=1; pos=1
    elif tt==pool[1]: p2+=1; pos=2
    elif tt==pool[2]: p3+=1; pos=3
    else: miss+=1; pos=9
    detail.append(dict(i=i,p1p=recs[i]["p"],d1=recs[i]["d"],t1=recs[i]["te"],
                       g6=g6,g9=g9,pool=pool[:3],cnt=[c[x] for x in g9],
                       p2p=recs[t]["p"],d2=recs[t]["d"],t2=tt,n2=recs[t]["num"],pos=pos))
nb=len(B); saved=p1+p2+p3
print("=== 9肖 80.58% 的构成分解 ===")
print("  底组 6 肖直接命中     %3d  %5.2f%%   （不加9肖也中）" % (base, base/nb*100))
print("  靠 补肖1 救回         %3d  %5.2f%%" % (p1, p1/nb*100))
print("  靠 补肖2 救回         %3d  %5.2f%%" % (p2, p2/nb*100))
print("  靠 补肖3 救回         %3d  %5.2f%%" % (p3, p3/nb*100))
print("  补3肖合计救回         %3d  %5.2f%%" % (saved, saved/nb*100))
print("  ---- 9肖合计          %3d  %5.2f%%" % (base+saved, (base+saved)/nb*100))
print("  仍不中                %3d  %5.2f%%" % (miss, miss/nb*100))
print()
print("  补3肖 = 12 个号，理论 12/49 = 24.49%%；实测救回 %.2f%%，超额 %+.2f" % (saved/nb*100, saved/nb*100-24.49))
print("  在底组没中的 %d 组里，补3肖救回 %.2f%%" % (nb-base, saved/(nb-base)*100))
print()
print("=== 每个补位单独命中率（各 1 个肖 = 4 号，理论 4/49 = 8.16%%）===")
for k in range(3):
    o=sum(1 for d in detail if d["pos"]==k+1)
    print("  补肖%d 独立命中 %d/%d = %5.2f%%   超额 %+.2f" % (k+1, o, nb, o/nb*100, o/nb*100-8.16))
print()
hotc=0
for i in B:
    t=i+1; g6=hot2(t); pool,c=patchpool(t,g6)
    hp=[x for x in sorted(ALL,key=lambda x:(-c[x],IX[x])) if x not in g6]
    if recs[t]["te"] in set(g6+hp[:3]): hotc+=1
print("  对照：同样9肖但补最热3 → %d/%d = %.2f%%   差 %+.2f" % (hotc, nb, hotc/nb*100, (base+saved-hotc)/nb*100))
print()
print("=== 补肖确实选的是冷肖（近10期频次）===")
allc=[x for d in detail for x in d["cnt"][6:]]
allb=[x for d in detail for x in d["cnt"][:6]]
print("  补肖平均频次 %.2f ；底组6肖平均频次 %.2f" % (sum(allc)/len(allc), sum(allb)/len(allb)))
print("  补肖频次取值分布:", dict(sorted(Counter(allc).items())))
print()
print("=== 分年 ===")
yr=defaultdict(lambda:[0,0])
for d in detail:
    y=recs[d["i"]]["y"]; yr[y][0]+=1
    if d["pos"]<9: yr[y][1]+=1
for y in sorted(yr):
    t,c=yr[y]; print("  %d %d/%d = %5.2f%%" % (y,c,t,c/t*100))
print()
runs=[];cur=0
for d in detail:
    if d["pos"]<9: cur+=1
    else:
        if cur: runs.append(cur)
        cur=0
if cur: runs.append(cur)
lrs=[];cur=0
for d in detail:
    if d["pos"]>=9: cur+=1
    else:
        if cur: lrs.append(cur)
        cur=0
if cur: lrs.append(cur)
print("B分支 连中 %d 段 最长 %d ；连败 %d 段 最长 %d 分布 %s" % (
    len(runs), max(runs), len(lrs), max(lrs) if lrs else 0, dict(Counter(lrs))))
print()
print("=== 最近 12 组 ===")
for d in detail[-12:]:
    print("  %s期 %s  9肖[%s] → 特%s%s  %s" % (d["p2p"], d["d2"], " ".join(d["g9"]), d["t2"], d["n2"], "中" if d["pos"]<9 else "未中"))
json.dump(detail, open("how9.json","w"), ensure_ascii=False)
print("\nsaved how9.json %d" % len(detail))
