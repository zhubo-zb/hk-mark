# -*- coding: utf-8 -*-
import json
from collections import Counter
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IX={x:i for i,x in enumerate(ALL)}
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ao=json.load(open("ao_all.json"))
# 追加 334
have={r["period"] for r in ao if int(r["year"])==2026}
if 334 not in have:
    nums="14,28,41,20,45,29,24".split(",")
    ao.append({"lotteryDate":"2026-11-30","year":"2026","period":334,"ns":"24",
               "numberList":[{"number":x,"shengXiao":None} for x in nums]})
ao=sorted(ao,key=lambda r:(r["lotteryDate"],int(r["period"])))
TBL={2026:{m:[n for n in range(1,50) if (n-1)%12==i] for i,m in enumerate(["马","蛇","龙","兔","虎","牛","鼠","猪","狗","鸡","猴","羊"])}}
def sx(n,d):
    y=int(d[:4]); cny={2020:"2020-01-25",2021:"2021-02-12",2022:"2022-02-01",2023:"2023-01-22",
        2024:"2024-02-10",2025:"2025-01-29",2026:"2026-02-17",2027:"2027-02-06"}
    yy = y if d>=cny[y] else y-1
    return ["马","蛇","龙","兔","虎","牛","鼠","猪","狗","鸡","猴","羊"][((n-1)%12+(2026-yy)%12)%12]
recs=[]
for r in ao:
    lst=r["numberList"]
    te=int(r["ns"]); 
    # 校验 shengXiao 与自算一致
    recs.append(dict(d=r["lotteryDate"],y=int(r["year"]),p=int(r["period"]),te=te,
                     sxs=lst[6].get("shengXiao")))
bad=[r for r in recs if r["sxs"] and r["sxs"]!=sx(r["te"],r["d"])]
print("shengXiao 校验不一致数:",len(bad), bad[:3])
for r in recs:
    if not r["sxs"]: r["sxs"]=sx(r["te"],r["d"])
N=len(recs); print("总期数",N, recs[0]["d"], recs[-1]["d"], recs[-1]["p"])
def cnt(t,fk=10):
    c=Counter()
    for r in recs[max(0,t-fk):t]: c[r["sxs"]]+=1
    return c
def cold6(t):
    b=BM[recs[t]["y"]];c=cnt(t)
    o=sorted(ALL,key=lambda x:(c[x],IX[x]))
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    return g
# 2026 表；其它年份按当年位移
def nums_of(s, y):
    yy=y if True else y
    shift=(2026-y)%12
    return sorted(n for n in range(1,50) if ALL[((n-1)%12+shift)%12]==s)
# 2026 表映射: ALL 顺序是 鼠牛虎兔龙蛇马羊猴鸡狗猪；2026 马年，1 号属马
def nums_of(s,y):
    shift=(2026-y)%12
    idx=ALL.index(s)
    out=[]
    for n in range(1,50):
        if ALL[(idx + (n-1))%12] if False else True: pass
    # 直接：2026 年 1 号=马，号码 n 的基准肖 = ALL[(IX['马']+n-1)%12]
    base=ALL[(IX["马"]+(n-1)-1)%12]
    return None
# 简化：号码 n 在年份 y 的生肖 = ALL[((n-1) + (2026-y)) % 12]  (因为 2026 年 1=n%12 -> 马?)
# 校验: 2026, n=1 -> ALL[0]='鼠' 错。用 sx() 反推最稳。
def nums_of(s,y):
    return [n for n in range(1,50) if sx(n,f"{y}-06-01")==s]
print("校验 2026 马:",nums_of("马",2026),"羊:",nums_of("羊",2026))

def pool(t,k=3):
    g=cold6(t)[:k]
    return g, sorted(sum([nums_of(s,recs[t]["y"]) for s in g],[]))
for start in (10,100,200,201):
    hit=0;tot=0;m=0
    for t in range(start,N):
        g,pp=pool(t,3)
        tot+=1; m+=len(pp)
        if recs[t]["te"] in pp: hit+=1
    print(f"start={start} 期数={tot} 命中={hit} {hit/tot*100:.2f}% 均码={m/tot:.2f}")

print("=== 从末位倒着取 k 肖 ===")
for k in range(1,7):
    hit=0;tot=0;m=0
    for t in range(201,N):
        g=cold6(t)[-k:]
        pp=sorted(sum([nums_of(s,recs[t]["y"]) for s in g],[]))
        tot+=1; m+=len(pp)
        if recs[t]["te"] in pp: hit+=1
    print(f"k={k} 期数={tot} 命中={hit} {hit/tot*100:.2f}% 均码={m/tot:.2f} 平衡线={m/tot/46*100:.2f}% 每元={(hit/tot-m/tot/46)*100:+.2f}%")

print("=== 旧口径确认 range(200,N-1) 不含334 ===")
for k in (1,3,6):
    hit=0;tot=0
    for t in range(200,N-1):
        g=cold6(t)[-k:]
        pp=sorted(sum([nums_of(s,recs[t]["y"]) for s in g],[]))
        tot+=1
        if recs[t]["te"] in pp: hit+=1
    print(f"k={k} {tot}期中{hit} {hit/tot*100:.2f}%")
print("=== 全区间 range(10,N) k=3 ===")
hit=0;tot=0
for t in range(10,N):
    g=cold6(t)[-3:]
    pp=sorted(sum([nums_of(s,recs[t]["y"]) for s in g],[]))
    tot+=1
    if recs[t]["te"] in pp: hit+=1
print(tot,hit,f"{hit/tot*100:.2f}%")
