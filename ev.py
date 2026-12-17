# -*- coding: utf-8 -*-
import json
from collections import Counter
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
def o_(t): return sorted(ALL,key=lambda x:(cnt(t)[x],IX[x]))
def coldn(t,n): return o_(t)[:n]
def hot2(t):
    b=BM[recs[t]["y"]];c=cnt(t);o=o_(t)
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    hot=sorted(g,key=lambda x:(-c[x],IX[x]))[:2]
    pool=[x for x in o if x not in g]
    return [x for x in g if x not in hot]+pool[:2]
def numof(g,y):
    bm=BM[y]; return sum(5 if x==bm else 4 for x in g)

G=[i for i in range(200,N-1,2)]
def ev2(f1,f2,odds=48):
    tot=0; n1s=0;n2s=0; w1=w2=w0=0
    for i in G:
        A=f1(i); B=f2(i)
        a=numof(A,recs[i]["y"]); b=numof(B,recs[i+1]["y"])
        n1s+=a; n2s+=b
        p1=recs[i]["te"] in set(A); p2=recs[i+1]["te"] in set(B)
        if p1: tot+= odds-a; w1+=1
        elif p2: tot+= odds-a-b; w2+=1
        else: tot+= -(a+b); w0+=1
    n=len(G)
    return dict(ev=tot/n, per=tot, n1=n1s/n, n2=n2s/n, w1=w1,w2=w2,w0=w0, n=n,
                hit=(w1+w2)/n*100)

print("=== 每组期望收益（赔率 1:48，两期都买、中了不追）===")
print("方案              均1   均2   | 命中  只1期 只2期 全失 | 每组EV  每100组")
print("-"*96)
CFG=[("6肖+8肖",hot2,lambda i: coldn(i+1,8)),
     ("6肖+9肖",hot2,lambda i: coldn(i+1,9)),
     ("6肖+10肖",hot2,lambda i: coldn(i+1,10)),
     ("6肖+11肖",hot2,lambda i: coldn(i+1,11)),
     ("6肖+12肖",hot2,lambda i: coldn(i+1,12)),
     ("7肖+11肖",lambda i: coldn(i,7),lambda i: coldn(i+1,11)),
     ("8肖+11肖",lambda i: coldn(i,8),lambda i: coldn(i+1,11)),
     ("10肖+10肖",lambda i: coldn(i,10),lambda i: coldn(i+1,10)),
     ("11肖+11肖",lambda i: coldn(i,11),lambda i: coldn(i+1,11))]
res={}
for nm,f1,f2 in CFG:
    d=ev2(f1,f2)
    res[nm]=d
    print("%-14s %4.1f  %4.1f  | %5.2f%% %4d %4d %4d | %+7.2f  %+8.1f"%(
        nm,d["n1"],d["n2"],d["hit"],d["w1"],d["w2"],d["w0"],d["ev"],d["ev"]*100))
print()
print("=== 换个算法：只买第2期（第1期只做信号不投钱）===")
for nm,n in [("8肖",8),("9肖",9),("10肖",10),("11肖",11)]:
    tot=0;c=0
    for i in G:
        B=coldn(i+1,n); b=numof(B,recs[i+1]["y"])
        if recs[i+1]["te"] in set(B): tot+=48-b
        else: tot+=-b
        c+=1
    print("  单押 %-4s 均%4.1f码  每组EV %+6.2f  每100组 %+7.1f"%(nm,c*0+numof(coldn(1,n),2026) if False else 0,tot/c,tot/c*100))
print()
print("=== 关键：1:48 下，11肖单期打平线 93.56%，实测 92.75% → 单押是亏的 ===")
print("=== 但两期追一次（第1期6肖不中才追11肖）能翻正，因为省掉了第1期的钱 ===")
for odds in [46,47,48,49]:
    d=ev2(hot2,lambda i: coldn(i+1,11),odds)
    print("  赔率 1:%d  6肖+11肖 每组EV %+6.2f"%(odds,d["ev"]))
json.dump(res,open("ev.json","w"),ensure_ascii=False)
