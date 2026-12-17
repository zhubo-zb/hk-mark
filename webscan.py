# -*- coding: utf-8 -*-
import json, datetime as dt
from collections import Counter
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IDX={s:i for i,s in enumerate(ALL)}
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
seq=[dict(d=r["lotteryDate"][:10], te=r["numberList"][6]["shengXiao"], n=int(r["numberList"][6]["number"]),
          pl=[int(x["number"]) for x in r["numberList"][:6]]) for r in ao]
N=len(seq)

# 多年的号→肖映射（按年）
Ymap={}
for r in ao:
    y=int(r["year"])
    m=Ymap.setdefault(y,{})
    for x in r["numberList"]:
        m[int(x["number"])]=x["shengXiao"]
def sx(num,y):
    if num<1 or num>49: num=((num-1)%49)+1
    return Ymap.get(y,{}).get(num)

def eval1(name, fn, need=1):
    ok=0; tot=0
    for i in range(need,N):
        p=fn(i)
        if not p: continue
        tot+=1
        if seq[i]["te"] in p: ok+=1
    return name, ok, tot, ok/tot*100

def eval6(name, fn, need=1):
    ok=0; tot=0; sz=0
    for i in range(need,N):
        p=fn(i)
        if not p: continue
        tot+=1; sz+=len(p)
        if seq[i]["te"] in p: ok+=1
    return name, ok, tot, ok/tot*100, sz/tot

res1=[]; res6=[]

# 1 连肖（上期重出）
res1.append(eval1("上期特肖重出（连肖）", lambda i:{seq[i-1]["te"]}))
# 2 上上期
res1.append(eval1("上上期特肖重出", lambda i:{seq[i-2]["te"]},2))
# 3 最近10期最热1肖
def hot(i,k=10):
    c=Counter(s["te"] for s in seq[i-k:i]); return {c.most_common(1)[0][0]}
res1.append(eval1("最近10期最热肖", lambda i:hot(i),10))
# 4 最近10期最冷
def cold(i,k=10):
    c=Counter(s["te"] for s in seq[i-k:i]); m=min(c[x] if x in c else 0 for x in ALL)
    return {x for x in ALL if (c[x] if x in c else 0)==m}
res1.append(eval1("最近10期最冷肖", lambda i:cold(i),10))
# 5 遗漏最久
def miss(i):
    last={}
    for j in range(i): last[seq[j]["te"]]=j
    return {max(ALL,key=lambda x:i-last.get(x,-100))}
res1.append(eval1("遗漏最久的肖", lambda i:miss(i),1))
# 6 最近20期最冷的6肖
def cold6(i,k=20):
    c=Counter(s["te"] for s in seq[i-k:i])
    order=sorted(ALL,key=lambda x:(c[x] if x in c else 0, IDX[x]))
    return set(order[:6])
res6.append(eval6("最近20期最冷 6 肖", lambda i:cold6(i),20))
# 6b 最近20期最热6肖
def hot6(i,k=20):
    c=Counter(s["te"] for s in seq[i-k:i])
    order=sorted(ALL,key=lambda x:(-(c[x] if x in c else 0), IDX[x]))
    return set(order[:6])
res6.append(eval6("最近20期最热 6 肖", lambda i:hot6(i),20))

# 7 上期特码+1
res1.append(eval1("上期特码 +1 的肖", lambda i:{sx(seq[i-1]["n"]+1,int(seq[i]["d"][:4]))}))
# 8 ×2 尾
def dbl(i):
    v=(seq[i-1]["n"]*2)%49 or 49
    s=sx(v,int(seq[i]["d"][:4])); return {s} if s else set()
res1.append(eval1("上期特码 ×2 的肖", dbl))
# 9 ÷2
def half(i):
    v=seq[i-1]["n"]//2 or 1
    s=sx(v,int(seq[i]["d"][:4])); return {s} if s else set()
res1.append(eval1("上期特码 ÷2 的肖", half))
# 10 平码和
def psum(i):
    v=sum(seq[i-1]["pl"])%49 or 49
    s=sx(v,int(seq[i]["d"][:4])); return {s} if s else set()
res1.append(eval1("上期 6 平码和 的肖", psum))
# 11 平码最大-最小
def prange(i):
    p=seq[i-1]["pl"]; v=(max(p)-min(p)) or 1
    s=sx(v,int(seq[i]["d"][:4])); return {s} if s else set()
res1.append(eval1("上期平码(最大−最小) 的肖", prange))
# 12 特码+平码最大
def tmax(i):
    v=(seq[i-1]["n"]+max(seq[i-1]["pl"]))%49 or 49
    s=sx(v,int(seq[i]["d"][:4])); return {s} if s else set()
res1.append(eval1("上期 (特码+平码最大) 的肖", tmax))
# 13 日期数字和
def dsum(i):
    d=dt.date.fromisoformat(seq[i]["d"]); v=(d.year+d.month+d.day)%12; return {ALL[v]}
res1.append(eval1("开奖日期数字和 mod12", dsum))
# 14 期号
def pnum(i):
    p=int(seq[i]["d"].replace("-",""))%12; return {ALL[p]}
res1.append(eval1("日期 8 位数字 mod12", pnum))

print("=== 只给 1 肖的方法（理论 8.33%）===")
for nm,ok,tot,r in res1:
    flag="  ★" if r-8.33>=3 else ("  ↑" if r>8.33 else "")
    print(f"  {nm:26s} {ok:4d}/{tot:4d} = {r:5.2f}%  {r-8.33:+.2f}{flag}")
print("\n=== 给 6 肖的方法（覆盖率对比）===")
for nm,ok,tot,r,sz in res6:
    cov=sz/12*100
    print(f"  {nm:26s} {ok:4d}/{tot:4d} = {r:5.2f}%  均{sz:.2f}肖 覆盖理论 {cov:.2f}%  差 {r-cov:+.2f}")
json.dump(dict(one=res1,six=res6),open("webscan.json","w"),ensure_ascii=False)
