# -*- coding: utf-8 -*-
import json
from collections import Counter, defaultdict
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
rows=json.load(open("hk_all.json"))
seen={}
for r in rows:
    k=(r["lotteryDate"], str(r["period"]))
    if k not in seen: seen[k]=r
recs=sorted(seen.values(), key=lambda r:(r["lotteryDate"], int(r["period"])))

# 口径自洽检查（按农历切点：用每月日为界太粗，这里按年 + 检查是否单值）
byy=defaultdict(lambda: defaultdict(Counter))
for r in recs:
    for it in r["numberList"]:
        n=int(it["number"])
        if n in (1,13,25,37,49): byy[r["year"]][n][it["shengXiao"]]+=1
bad=[y for y in sorted(byy) if len({byy[y][n].most_common(1)[0][0] for n in (1,13,25,37,49) if byy[y][n]})>1]
print("年份口径不自洽的:", bad[:20], "共", len(bad))

data=[]
for r in recs:
    y=int(r["year"])
    data.append(dict(date=r["lotteryDate"][:10], year=y, period=int(r["period"]),
                     te=r["numberList"][6]["shengXiao"], teNum=int(r["numberList"][6]["number"])))
n=len(data)
print(f"\n港彩 {n} 期  {data[0]['date']} ~ {data[-1]['date']}")

BASE=["鼠","牛","虎","兔","龙","猪"]
BMY={1976:"龙",1977:"蛇",1978:"马",1979:"羊",1980:"猴",1981:"鸡",1982:"狗",1983:"猪",
     1984:"鼠",1985:"牛",1986:"虎",1987:"兔",1988:"龙",1989:"蛇",1990:"马",1991:"羊",
     1992:"猴",1993:"鸡",1994:"狗",1995:"猪",1996:"鼠",1997:"牛",1998:"虎",1999:"兔",
     2000:"龙",2001:"蛇",2002:"马",2003:"羊",2004:"猴",2005:"鸡",2006:"狗",2007:"猪",
     2008:"鼠",2009:"牛",2010:"虎",2011:"兔",2012:"龙",2013:"蛇",2014:"马",2015:"羊",
     2016:"猴",2017:"鸡",2018:"狗",2019:"猪",2020:"鼠",2021:"牛",2022:"虎",2023:"兔",
     2024:"龙",2025:"蛇",2026:"马"}
def bs(r):
    s=set(BASE); s.add(BMY[r["year"]]); return s

def one_rate(sets):
    return sum(1 for i,s in enumerate(sets) if data[i]["te"] in s)/n*100
def two_rate(sets):
    g=0; ok=0
    for i in range(0,n-1,2):
        g+=1
        if data[i]["te"] in sets[i] or data[i+1]["te"] in sets[i+1]: ok+=1
    return ok/g*100, g
def avg(sets): return sum(len(s) for s in sets)/n

b=[bs(r) for r in data]
print(f"\n=== 底组+本命肖（搬澳彩那套）===")
print(f"  单期 {one_rate(b):.2f}%   两期 {two_rate(b)[0]:.2f}%   均{avg(b):.2f}肖  ({two_rate(b)[1]}组)")
print(f"  纯底组6肖  单期 {sum(1 for i in range(n) if data[i]['te'] in BASE)/n*100:.2f}%")

# 按年分段看
print("\n  分年（两期）:")
for y in range(2017,2027):
    idx=[i for i in range(0,n-1,2) if data[i]["year"]==y and data[i+1]["year"]==y]
    if len(idx)<10: continue
    ok=sum(1 for i in idx if data[i]["te"] in b[i] or data[i+1]["te"] in b[i+1])
    print(f"    {y}  {ok/len(idx)*100:5.1f}%  ({len(idx)}组)")

# 条件补肖 k
ORDER=["马","猴","羊","鸡","狗","蛇","猪","牛","龙","鼠","虎","兔"]
IDX={s:i for i,s in enumerate(ALL)}
print("\n=== 条件补肖阶梯（第1期空才补）===")
for k in range(0,6):
    s1=[];s2=[]
    for i in range(0,n-1,2):
        r1,r2=data[i],data[i+1]
        a=set(bs(r1)); c=set(bs(r2))
        if r1["te"] not in a:
            pool=[x for x in ORDER if x not in c]
            c.update(pool[:k])
        s1.append(a); s2.append(c)
    ok=sum(1 for j in range(n//2) if data[2*j]["te"] in s1[j] or data[2*j+1]["te"] in s2[j])
    av=(sum(len(x) for x in s1)+sum(len(x) for x in s2))/(n-1)
    print(f"  k={k}  两期 {ok/(n//2)*100:5.2f}%  均{av:5.2f}肖")

# 环形补肖 k=3
print("\n=== 环形补肖（不补锚自己）===")
for k in [2,3,4]:
    s1=[];s2=[]
    for i in range(0,n-1,2):
        r1,r2=data[i],data[i+1]
        a=set(bs(r1)); c=set(bs(r2))
        if r1["te"] not in a:
            x=IDX[r1["te"]]
            order=[ALL[(x+d)%12] for d in (1,-1,2,-2,3,-3,4,-4,5,-5,6)]
            pool=[z for z in order if z not in c]
            c.update(pool[:k])
        s1.append(a); s2.append(c)
    ok=sum(1 for j in range(n//2) if data[2*j]["te"] in s1[j] or data[2*j+1]["te"] in s2[j])
    av=(sum(len(x) for x in s1)+sum(len(x) for x in s2))/(n-1)
    print(f"  k={k}  两期 {ok/(n//2)*100:5.2f}%  均{av:5.2f}肖")

json.dump(data,open("hk_recs.json","w"),ensure_ascii=False)
