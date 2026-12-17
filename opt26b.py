# -*- coding: utf-8 -*-
import json
from collections import Counter, defaultdict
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
def cold6(t):
    b=BM[recs[t]["y"]];c=cnt(t)
    o=sorted(ALL,key=lambda x:(c[x],IX[x]))
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    return g
def hot2(t):
    b=BM[recs[t]["y"]];c=cnt(t)
    o=sorted(ALL,key=lambda x:(c[x],IX[x]))
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    hot=sorted(g,key=lambda x:(-c[x],IX[x]))[:2]
    pool=[x for x in o if x not in g]
    return [x for x in g if x not in hot]+pool[:2]
def coldn(t,n):
    c=cnt(t); return sorted(ALL,key=lambda x:(c[x],IX[x]))[:n]
def addp(t,g,k):
    c=cnt(t); pool=[x for x in sorted(ALL,key=lambda x:(c[x],IX[x])) if x not in g]
    return g+pool[:k]

G26=[i for i in range(200,N-1,2) if recs[i]["y"]==2026]
GALL=list(range(200,N-1,2))

def stat(fa,fb,S):
    seq=[];num=0
    for i in S:
        A=fa(i); B=fb(i,A)
        a=recs[i]["te"] in set(A); b=recs[i+1]["te"] in set(B)
        seq.append(1 if (a or b) else 0)
        num+=len(A)+len(B)
    ok=sum(seq);n=len(seq)
    mx=0;cur=0;dist=Counter()
    for v in seq:
        if not v: cur+=1
        else:
            if cur: dist[cur]+=1
            cur=0
        mx=max(mx,cur)
    if cur: dist[cur]+=1
    return ok,n,ok/n*100,n-ok,mx,dict(sorted(dist.items())),num/(2*n)

CFG=[("8肖（现状）",hot2,lambda i,A: addp(i+1,hot2(i+1),2)),
     ("第2期9肖（多加1肖）",hot2,lambda i,A: addp(i+1,hot2(i+1),3)),
     ("第2期10肖",hot2,lambda i,A: addp(i+1,hot2(i+1),4)),
     ("全程9肖",lambda i: coldn(i,9),lambda i,A: coldn(i+1,9)),
     ("全程10肖",lambda i: coldn(i,10),lambda i,A: coldn(i+1,10))]

print("方案                      | 2026 命中          未中 最长连 | 全量 命中           未中 最长连 | 均码")
print("-"*118)
out={}
for nm,fa,fb in CFG:
    r26=stat(fa,fb,G26); ra=stat(fa,fb,GALL)
    out[nm]=dict(r26=r26,ra=ra)
    print("%-24s | %3d/%3d=%5.2f%%   %2d   %2d  | %4d/%4d=%5.2f%%  %3d   %2d  | %.2f"%(
        nm,r26[0],r26[1],r26[2],r26[3],r26[4],ra[0],ra[1],ra[2],ra[3],ra[4],r26[6]))
    print("   2026 连败分布 %s | 全量连败分布 %s"%(r26[5],ra[5]))
print()
print("=== 208-213 那一段 6 期全没中，逐期看 ===")
for i in [206,208,210,212,214]:
    A=hot2(i); B8=addp(i+1,hot2(i+1),2); B9=addp(i+1,hot2(i+1),3)
    print("  %s期 6肖[%s] → %s%s %s | 8肖[%s] → %s%s %s | 9肖[%s] → %s" % (
        recs[i]["p"],"".join(A),recs[i]["te"],recs[i]["num"],"中" if recs[i]["te"] in set(A) else "未",
        "".join(B8),recs[i+1]["te"],recs[i+1]["num"],"中" if recs[i+1]["te"] in set(B8) else "未",
        "".join(B9), "中" if recs[i+1]["te"] in set(B9) else "未"))
print()
print("=== 若换成第2期9肖，2026 还剩下哪几组没中 ===")
for i in G26:
    A=hot2(i); B=addp(i+1,hot2(i+1),3)
    if not (recs[i]["te"] in set(A) or recs[i+1]["te"] in set(B)):
        print("  %s/%s 6肖[%s]→%s%s | %s 9肖[%s]→%s%s"%(recs[i]["p"],recs[i]["d"],
            "".join(A),recs[i]["te"],recs[i]["num"],recs[i+1]["p"],"".join(B),recs[i+1]["te"],recs[i+1]["num"]))
json.dump({k:{"r26":[v["r26"][0],v["r26"][1],v["r26"][2],v["r26"][3],v["r26"][4],v["r26"][5],v["r26"][6]],
              "ra":[v["ra"][0],v["ra"][1],v["ra"][2],v["ra"][3],v["ra"][4],v["ra"][5],v["ra"][6]]}
           for k,v in out.items()},open("opt26.json","w"),ensure_ascii=False)
