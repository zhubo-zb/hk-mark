# -*- coding: utf-8 -*-
import json
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
seq=[dict(d=r["lotteryDate"][:10], y=int(r["year"]), te=r["numberList"][6]["shengXiao"],
          n=int(r["numberList"][6]["number"])) for r in ao]
N=len(seq)
ORDER=["马","猴","羊","鸡","狗","蛇","猪","牛","龙","鼠","虎","兔"]
print(f"{N} 期\n")
print("每年本命肖 5 号效应：")
for y in sorted(BM):
    cnt=sum(1 for s in seq if s["y"]==y and s["te"]==BM[y])
    tot=sum(1 for s in seq if s["y"]==y)
    print(f"  {y} {BM[y]}年  本命肖命中 {cnt}/{tot} = {cnt/tot*100:.2f}%  (5/49=10.20)")

print("\n=== 数学最优：N 肖 = 本命肖 + 补满（每年按当年本命肖）===")
print("<=N肖>  单期实测   单期理论   两期实测   两期理论   均覆盖号数")
rows=[]
for k in range(1,13):
    ok1=0; ok2=0; g2=0; tot=0; nums=0
    for i,s in enumerate(seq):
        bm=BM[s["y"]]
        pool=[bm]+[x for x in ORDER if x!=bm]
        grp=set(pool[:k])
        cnt=5+4*(k-1)
        if k==12: cnt=49
        nums+=cnt
        tot+=1
        if s["te"] in grp: ok1+=1
    for i in range(0,N-1,2):
        g2+=1
        a=BM[seq[i]["y"]]; b=BM[seq[i+1]["y"]]
        ga=set(([a]+[x for x in ORDER if x!=a])[:k])
        gb=set(([b]+[x for x in ORDER if x!=b])[:k])
        if seq[i]["te"] in ga or seq[i+1]["te"] in gb: ok2+=1
    avg=nums/N
    t1=avg/49*100
    t2=(1-(1-t1/100)**2)*100
    rows.append((k,ok1/tot*100,t1,ok2/g2*100,t2,avg))
    print(f"  {k:2d}肖   {ok1/tot*100:6.2f}%   {t1:6.2f}%   {ok2/g2*100:6.2f}%   {t2:6.2f}%   {avg:5.2f} 号")
json.dump(rows,open("mathopt.json","w"))
