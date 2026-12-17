# -*- coding: utf-8 -*-
import json
from collections import Counter
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(d=r["lotteryDate"],y=int(r["year"]),te=int(r["ns"])) for r in ao]
N=len(recs)
def hotpool(sub, w=None, inner="hot"):
    seg=sub if w is None else sub[-w:]
    c=Counter(r["te"] for r in seg)
    tc={t:sum(c[x] for x in range(1,50) if x%10==t) for t in range(10)}
    order=sorted(range(10),key=lambda t:(-tc[t],t)); tier={t:j for j,t in enumerate(order)}
    if inner=="hot": key=lambda x:(tier[x%10],-c[x],x)
    else: key=lambda x:(tier[x%10],c[x],x)
    return sorted(sorted(range(1,50),key=key)[:13])
def rate(pool,sub):
    h=sum(1 for r in sub if r["te"] in pool); return h,len(sub),h/len(sub)*100

# 训练 = 前 45%（约2020-2023初），验证 = 后面
sp=int(N*0.45)
for lab,pool in [("cum|hot 前45%选定",hotpool(recs[:sp])),
                 ("w120|hot 前45%选定",hotpool(recs[:sp],120))]:
    print(lab,pool)
    for y in [2020,2021,2022,2023,2024,2025,2026]:
        sub=[r for r in recs if r["y"]==y]
        h,m,p=rate(pool,sub)
        print(f"   {y}: {h}/{m} = {p:.2f}%")
    h,m,p=rate(pool,recs[sp:])
    print(f"   样本外合计 {h}/{m} = {p:.2f}%")
print()
# 训练 2020-2022，验证 2023-2026
tr=[r for r in recs if r["y"]<=2022]; va=[r for r in recs if r["y"]>=2023]
for lab,pool in [("cum|hot",hotpool(tr)),("w300|hot",hotpool(tr,300)),("w120|hot",hotpool(tr,120))]:
    h,m,p=rate(pool,va)
    print(f"{lab:10s} 训练期池{pool} → 2023-2026 验证 {h}/{m} = {p:.2f}%")
# 反向：训练 2023-2026，验证 2020-2022
tr2=[r for r in recs if r["y"]>=2023]; va2=[r for r in recs if r["y"]<=2022]
for lab,pool in [("cum|hot",hotpool(tr2))]:
    h,m,p=rate(pool,va2)
    print(f"{lab:10s} 反向：2023-2026选池 → 2020-2022 {h}/{m} = {p:.2f}%")
