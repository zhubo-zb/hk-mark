# -*- coding: utf-8 -*-
import json
from collections import Counter, OrderedDict
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IX={x:i for i,x in enumerate(ALL)}
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马",2027:"羊"}
ao=json.load(open("ao_all.json"))
have={int(r["period"]) for r in ao if int(r["year"])==2026}
if 334 not in have:
    nums="14,28,41,20,45,29,24".split(",")
    ao.append({"lotteryDate":"2026-11-30","year":"2026","period":334,"ns":"24",
               "numberList":[{"number":x} for x in nums]})
ao=sorted(ao,key=lambda r:(r["lotteryDate"],int(r["period"])))
CNY={2020:"2020-01-25",2021:"2021-02-12",2022:"2022-02-01",2023:"2023-01-22",
     2024:"2024-02-10",2025:"2025-01-29",2026:"2026-02-17",2027:"2027-02-06"}
Z26=["马","蛇","龙","兔","虎","牛","鼠","猪","狗","鸡","猴","羊"]
def sx(n,d):
    y=int(d[:4]); yy=y if d>=CNY[y] else y-1
    return Z26[((n-1)%12+(2026-yy)%12)%12]
def nums_of(s,y,m=6):
    return [n for n in range(1,50) if sx(n,f"{y}-{m:02d}-01")==s]
recs=[]
for r in ao:
    te=int(r["ns"])
    recs.append(dict(d=r["lotteryDate"],y=int(r["year"]),p=int(r["period"]),te=te,sx=sx(te,r["lotteryDate"])))
N=len(recs)
def cold6(t):
    b=BM[recs[t]["y"]]; c=Counter(recs[i]["sx"] for i in range(max(0,t-10),t))
    o=sorted(ALL,key=lambda x:(c[x],IX[x]))
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    return g
rows=[]
for t in range(201,N):
    g3=cold6(t)[-3:]
    y=recs[t]["y"]
    pp=sorted(sum([nums_of(s,y,6 if y>=2026 else 6) for s in g3],[]))
    rows.append(dict(p=recs[t]["p"],d=recs[t]["d"],te=recs[t]["te"],sx=recs[t]["sx"],
                     g=g3,c=pp,hit=recs[t]["te"] in pp))
# 335 期
t=N-1
g6=cold6(t); g3=g6[-3:]
nextpool=sorted(sum([nums_of(s,2027 if False else 2026) for s in g3],[]))
tot=len(rows); hit=sum(r["hit"] for r in rows)
yr=OrderedDict()
for r in rows:
    y=r["d"][:4]; yr.setdefault(y,[0,0])
    yr[y][0]+=1; yr[y][1]+=1 if r["hit"] else 0
# 连空/连中
cur=0; mx=(0,None)
for r in rows:
    if r["hit"]: cur=0
    else:
        cur+=1
        if cur>mx[0]: mx=(cur,r["p"])
# 当前连续未中（从最后往前）
cc=0
for r in reversed(rows):
    if r["hit"]: break
    cc+=1
out=dict(total=tot,hit=hit,rate=hit/tot*100,avg=sum(len(r["c"]) for r in rows)/tot,
         years=[(k,v[0],v[1],v[1]/v[0]*100) for k,v in yr.items()],
         maxmiss=mx[0],maxmiss_end=mx[1],curmiss=cc,
         next_g6=g6,next_g3=g3,next_pool=nextpool,next_period=335,next_date="2026-12-01",
         rows=rows)
json.dump(out,open("c3_data.json","w"),ensure_ascii=False)
print(f"总{tot} 中{hit} {hit/tot*100:.2f}% 均码{out['avg']:.2f} 平衡{out['avg']/46*100:.2f}%")
print("逐年:",[(k,f"{h}/{n} {p:.2f}%") for k,n,h,p in out["years"]])
print("最长连空",mx,"当前连空",cc)
print("335 六肖",g6,"三肖",g3,"码",nextpool,len(nextpool))
