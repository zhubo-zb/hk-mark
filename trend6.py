# -*- coding: utf-8 -*-
import json
from collections import Counter
from datetime import date
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IX={x:i for i,x in enumerate(ALL)}
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[]
for r in ao:
    nl=r["numberList"]
    recs.append(dict(d=r["lotteryDate"],y=int(r["year"]),te=nl[6]["shengXiao"],
        tn=int(nl[6]["number"]),tc=nl[6]["color"],
        pl=[x["shengXiao"] for x in nl[:6]],pn=[int(x["number"]) for x in nl[:6]],
        pc=[x["color"] for x in nl[:6]]))
N=len(recs)
GAN="甲乙丙丁戊己庚辛壬癸";ZHI="子丑寅卯辰巳午未申酉戌亥"
ZWX={"子":"水","丑":"土","寅":"木","卯":"木","辰":"土","巳":"火","午":"火","未":"土","申":"金","酉":"金","戌":"土","亥":"水"}
GWX={"甲":"木","乙":"木","丙":"火","丁":"火","戊":"土","己":"土","庚":"金","辛":"金","壬":"水","癸":"水"}
Z2X={"子":"鼠","丑":"牛","寅":"虎","卯":"兔","辰":"龙","巳":"蛇","午":"马","未":"羊","申":"猴","酉":"鸡","戌":"狗","亥":"猪"}
def gz(ds):
    y,m,dd=map(int,ds.split("-")); J=date(y,m,dd).toordinal()+1721425; k=(J+49)%60
    return GAN[k%10],ZHI[k%12]
for r in recs: r["gz"]=gz(r["d"])
LH={"鼠":"牛","牛":"鼠","虎":"猪","猪":"虎","兔":"狗","狗":"兔","龙":"鸡","鸡":"龙","蛇":"猴","猴":"蛇","马":"羊","羊":"马"}
LC={"鼠":"马","马":"鼠","牛":"羊","羊":"牛","虎":"猴","猴":"虎","兔":"鸡","鸡":"兔","龙":"狗","狗":"龙","蛇":"猪","猪":"蛇"}
HAI={"鼠":"羊","羊":"鼠","牛":"马","马":"牛","虎":"蛇","蛇":"虎","兔":"龙","龙":"兔","猴":"猪","猪":"猴","鸡":"狗","狗":"鸡"}
S3G=[{"猴","鼠","龙"},{"蛇","鸡","牛"},{"虎","马","狗"},{"猪","兔","羊"}]
XWX={"虎":"木","兔":"木","蛇":"火","马":"火","牛":"土","龙":"土","羊":"土","狗":"土","猴":"金","鸡":"金","鼠":"水","猪":"水"}
SHENG={"木":"火","火":"土","土":"金","金":"水","水":"木"}
def ring(a,b):
    d=abs(IX[a]-IX[b]); return min(d,12-d)
def n2x(n,y):
    if n in (1,13,25,37,49): return BM[y]
    b=IX[BM[y]]
    return ALL[(b-(n-1))%12]
COLORN=[[1,2,7,8,12,13,18,19,23,24,29,30,34,35,40,45,46],
        [3,4,9,10,14,15,20,25,26,31,36,37,41,42,47,48],
        [5,6,11,16,17,21,22,27,28,32,33,38,39,43,44,49]]
h=recs
def scores(t):
    last=recs[t-1]; S={}
    hist=recs[:t]
    def cnt(k,plain=False):
        c=Counter()
        for r in hist[-k:]:
            if plain:
                for x in r["pl"]: c[x]+=1
            else: c[r["te"]]+=1
        return c
    f20=cnt(20)
    for k in (5,10,20,50):
        c=cnt(k)
        S[f"热肖{k}"]={x:c[x] for x in ALL}; S[f"冷肖{k}"]={x:-c[x] for x in ALL}
    miss={}
    for x in ALL:
        m=0
        for r in reversed(hist):
            if r["te"]==x: break
            m+=1
        miss[x]=m
    S["遗漏最久"]=dict(miss); S["遗漏最近"]={x:-miss[x] for x in ALL}
    for k in (5,10,20):
        c=cnt(k,True); S[f"平码热{k}"]={x:c[x] for x in ALL}; S[f"平码冷{k}"]={x:-c[x] for x in ALL}
    S["离上期最近"]={x:-ring(x,last["te"]) for x in ALL}
    S["离上期最远"]={x:ring(x,last["te"]) for x in ALL}
    S["六合"]={x:(2 if LH[x]==last["te"] else 0) for x in ALL}
    S["六冲"]={x:(2 if LC[x]==last["te"] else 0) for x in ALL}
    S["三合"]={x:(1 if any(x in g and last["te"] in g for g in S3G) else 0) for x in ALL}
    S["六害"]={x:(2 if HAI[x]==last["te"] else 0) for x in ALL}
    S["本命肖"]={x:(3 if x==BM[last["y"]] else 0) for x in ALL}
    S["连出上期肖"]={x:(3 if x==last["te"] else 0) for x in ALL}
    S["上期平码肖"]={x:(2 if x in last["pl"] else 0) for x in ALL}
    S["上期空平码肖"]={x:(2 if x not in last["pl"] else 0) for x in ALL}
    t1=last["tn"]; y=last["y"]
    S["特码×2"]={x:(3 if x==n2x((t1*2-1)%49+1,y) else 0) for x in ALL}
    S["特码×3"]={x:(3 if x==n2x((t1*3-1)%49+1,y) else 0) for x in ALL}
    S["特码×7"]={x:(3 if x==n2x((t1*7-1)%49+1,y) else 0) for x in ALL}
    S["特码+1"]={x:(3 if x==n2x((t1%49)+1,y) else 0) for x in ALL}
    sm=sum(last["pn"])
    S["平码和"]={x:(3 if x==n2x((sm-1)%49+1,y) else 0) for x in ALL}
    mm=max(last["pn"])-min(last["pn"])
    S["平码最大−最小"]={x:(3 if x==n2x((mm-1)%49+1,y) else 0) for x in ALL}
    S["平码最大+最小"]={x:(3 if x==n2x(((max(last["pn"])+min(last["pn"])-1)%49)+1,y) else 0) for x in ALL}
    S["特尾对应肖"]={x:(3 if x==ALL[IX[BM[y]]-(t1%10)] else 0) for x in ALL}
    S["同日支肖"]={x:(2 if x==Z2X[last["gz"][1]] else 0) for x in ALL}
    S["日干同气"]={x:(2 if XWX[x]==GWX[last["gz"][0]] else 0) for x in ALL}
    S["日支同气"]={x:(2 if XWX[x]==ZWX[last["gz"][1]] else 0) for x in ALL}
    S["日干生"]={x:(2 if SHENG[GWX[last["gz"][0]]]==XWX[x] else 0) for x in ALL}
    S["日支生"]={x:(2 if SHENG[ZWX[last["gz"][1]]]==XWX[x] else 0) for x in ALL}
    cs=set(n2x(n,y) for n in COLORN[last["tc"]-1])
    S["同波色"]={x:(2 if x in cs else 0) for x in ALL}
    S["异波色"]={x:(2 if x not in cs else 0) for x in ALL}
    d2=ring  # 反向距离
    S["对肖(跨6)"]={x:(2 if ring(x,last["te"])==6 else 0) for x in ALL}
    S["斜肖±1"]={x:(2 if ring(x,last["te"])==1 else 0) for x in ALL}
    return S, f20
names=None; hit={}; tot=0; base=0
for t in range(200,N):
    S,f20=scores(t)
    if names is None: names=list(S.keys()); hit={n:0 for n in names}
    tot+=1
    y=recs[t]["y"]; te=recs[t]["te"]
    bmset=set(([BM[y]]+[x for x in ALL if x!=BM[y]])[:6])
    if te in bmset: base+=1
    for n in names:
        sc=S[n]
        top=sorted(ALL,key=lambda x:(-sc[x],-f20[x],IX[x]))[:6]
        if te in top: hit[n]+=1
print(f"回测 {tot} 期（第200期起）  基准（本命肖固定6肖）{base/tot*100:.2f}%\n")
print(f"{'走势规则':16s}{'命中':>7s}{'命中率':>8s}{'超基准':>8s}")
for n,v in sorted(hit.items(),key=lambda kv:-kv[1]):
    print(f"{n:16s}{v:7d}{v/tot*100:7.2f}%{(v-base)/tot*100:+8.2f}")
