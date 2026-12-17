# -*- coding: utf-8 -*-
import json
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ORDER=["马","猴","羊","鸡","狗","蛇","猪","牛","龙","鼠","虎","兔"]
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
seq=[dict(y=int(r["year"]),te=r["numberList"][6]["shengXiao"],n=int(r["numberList"][6]["number"])) for r in ao]
N=len(seq); G=N//2
def grp(y,k):
    bm=BM[y]; return set(([bm]+[x for x in ORDER if x!=bm])[:k])
print("=== 6 肖两期 + 第1期空才补 k 肖 ===")
for k in range(0,5):
    ok=0; totnum=0
    for i in range(G):
        a=grp(seq[2*i]["y"],6); b=grp(seq[2*i+1]["y"],6)
        if seq[2*i]["te"] not in a and k>0:
            pool=[x for x in ORDER if x not in b]
            b=b|set(pool[:k])
        totnum+=len(a)+len(b)
        if seq[2*i]["te"] in a or seq[2*i+1]["te"] in b: ok+=1
    av=totnum/(G*2); n1=4*6+1
    print(f"  k={k}  {ok/G*100:5.2f}%  每期均 {av:.2f} 肖 ≈ {(4*av+1):.1f} 号")

print("\n=== 6 肖两期（固定，不补）===")
ok=sum(1 for i in range(G) if seq[2*i]["te"] in grp(seq[2*i]["y"],6) or seq[2*i+1]["te"] in grp(seq[2*i+1]["y"],6))
print(f"  {ok}/{G} = {ok/G*100:.2f}%")

print("\n=== N 肖两期（要 80%+ 最小 N）===")
for k in range(6,10):
    ok=sum(1 for i in range(G) if seq[2*i]["te"] in grp(seq[2*i]["y"],k) or seq[2*i+1]["te"] in grp(seq[2*i+1]["y"],k))
    n=4*k+1
    print(f"  {k}肖({n}号) × 2 期  {ok/G*100:5.2f}%")

print("\n=== 混合：6 肖 + 补 m 个散码（单期）===")
for m in range(0,19,2):
    # 6肖(25号) + 补 25 之后的连续号
    ok=0
    for i,s in enumerate(seq):
        g=grp(s["y"],6)
        nums=set()
        for x in range(1,50):
            pass
        if s["te"] in g: ok+=1; continue
        # 补号：把不在 g 里、号数最小的 m 个
        cand=[x for x in range(1,50)]
        # 需要号→肖映射
        ok+=0
    # 跳过复杂,用理论
    n=25+m
    print(f"  6肖 + {m} 码 = {n} 号  理论 {n/49*100:5.2f}%  两期 {(1-(1-n/49)**2)*100:5.2f}%")

print("\n=== 直接买号：n 码单期 ===")
for n in [25,30,35,38,39,40]:
    cnt=sum(1 for r in ao if int(r["numberList"][6]["number"])<=n)
    print(f"  {n} 码  实测 {cnt/N*100:5.2f}%  理论 {n/49*100:5.2f}%  两期理论 {(1-(1-n/49)**2)*100:5.2f}%")
