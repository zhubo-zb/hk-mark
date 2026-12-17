# -*- coding: utf-8 -*-
"""近 5 期「热肖」到底该不该排除：频次分组实测 + 直接对押"""
import json, math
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

def freq(t,w):
    c=Counter(r["z"] for r in recs[max(0,t-w):t])
    return {z:c[z] for z in ALL}

# ---------- 一、频次分组：下期该肖开出率 ----------
print("=== 一、近 5 期该肖出现 k 次 → 下期它开出特码的比例 ===")
agg={}   # k -> [命中, 权重分母(按码数)]
raw={}
for t in range(5,N):
    f=freq(t,5); b=BM[recs[t]["zy"]]; cur=recs[t]["z"]; y=recs[t]["zy"]
    for z in ALL:
        k=f[z]
        # 每肖的码数：本命 5，其他 4
        ncode = 5 if z==b else 4
        agg.setdefault(k,[0,0.0,0])
        agg[k][0]+= (1 if cur==z else 0)
        agg[k][1]+= ncode/49      # 期望次数
        agg[k][2]+= 1
print(" k   样本(肖次)  实际开出   按码数期望   差")
for k in sorted(agg):
    hit,exp,n=agg[k]
    if n==0: continue
    print(" %d   %7d   %7d  %6.2f%%   %6.2f%%  %+5.2f%%"%(
        k,n,hit,hit/n*100,exp/n*100,(hit-exp)/n*100))

# ---------- 二、直接对押：最热 6 肖 vs 最冷 6 肖 ----------
print()
print("=== 二、押「近 5 期最热 6 肖」vs「最冷 6 肖」（同码数算法：本命 5 码，其余 4 码）===")
def numof(g,y):
    b=BM[y]; return sum(5 if z==b else 4 for z in g)
def pick(t,rev):
    f=freq(t,5)
    if rev: return sorted(ALL,key=lambda z:(-f[z],IX[z]))[:6]     # 最热 6
    return sorted(ALL,key=lambda z:(f[z],IX[z]))[:6]             # 最冷 6
for tag,rev in [("最热 6 肖",True),("最冷 6 肖",False)]:
    ok=0; nc=0.0
    for t in range(5,N):
        g=pick(t,rev); y=recs[t]["zy"]
        nc+=numof(g,y); ok+= (recs[t]["z"] in set(g))
    n=N-5
    print("  %-10s 命中 %4d/%d = %5.2f%%   均码 %5.2f   打平线(1:48) %5.2f%%  余量 %+5.2f"%(
        tag,ok,n,ok/n*100,nc/n,nc/n/48*100,ok/n*100-nc/n/48*100))
# 基准：随机 6 肖（固定 鼠牛虎兔龙蛇）
for tag,g in [("固定前6肖(基准)",['鼠','牛','虎','兔','龙','蛇'])]:
    ok=0; nc=0.0
    for t in range(5,N):
        y=recs[t]["zy"]; nc+=numof(g,y); ok+=(recs[t]["z"] in set(g))
    n=N-5
    print("  %-10s 命中 %4d/%d = %5.2f%%   均码 %5.2f   打平线 %5.2f%%  余量 %+5.2f"%(
        tag,ok,n,ok/n*100,nc/n,nc/n/48*100,ok/n*100-nc/n/48*100))

# ---------- 三、把最热 1~3 肖剔掉，从冷肖补 ----------
print()
print("=== 三、在「近 10 期冷肖 6 肖」里，剔除近 5 期最热的 n 肖，用次冷补 ===")
def cold6_10(t):
    c=Counter()
    for r in recs[max(0,t-10):t]: c[r["z"]]+=1
    b=BM[recs[t]["zy"]]
    o=sorted(ALL,key=lambda x:(c[x],IX[x]))
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    return g
for k in range(0,4):
    ok=0; nc=0.0
    for t in range(10,N):
        g=cold6_10(t); f5=freq(t,5); y=recs[t]["zy"]
        if k:
            hot=sorted(g,key=lambda z:(-f5[z],IX[z]))[:k]
            rest=[z for z in g if z not in hot]
            f10=Counter(r["z"] for r in recs[max(0,t-10):t])
            pool=[z for z in sorted(ALL,key=lambda x:(f10[x],f5[x],IX[x])) if z not in g]
            g=rest+pool[:k]
        nc+=numof(g,y); ok+=(recs[t]["z"] in set(g))
    n=N-10
    print("  剔热 %d 肖  命中 %5.2f%%   均码 %5.2f   余量 %+5.3f"%(
        k,ok/n*100,nc/n,ok/n*100-nc/n/48*100))

# ---------- 四、分年：最热 6 vs 最冷 6 ----------
print()
print("=== 四、分年验证（最热 6 肖 / 最冷 6 肖）===")
for y in range(2020,2027):
    S=[t for t in range(5,N) if recs[t]["zy"]==y]
    if not S: continue
    o1=sum(1 for t in S if recs[t]["z"] in set(pick(t,True)))
    o2=sum(1 for t in S if recs[t]["z"] in set(pick(t,False)))
    print("  %d  期数 %3d   最热 %5.2f%%   最冷 %5.2f%%   差 %+5.2f"%(
        y,len(S),o1/len(S)*100,o2/len(S)*100,o2/len(S)*100-o1/len(S)*100))
