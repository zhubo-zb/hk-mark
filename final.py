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
def hot2(t):
    b=BM[recs[t]["y"]];c=cnt(t);o=o_(t)
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    hot=sorted(g,key=lambda x:(-c[x],IX[x]))[:2]
    pool=[x for x in o if x not in g]
    return [x for x in g if x not in hot]+pool[:2]
def cold6(t):
    b=BM[recs[t]["y"]];o=o_(t)
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    return g
def addp(t,g,k):
    o=o_(t); pool=[x for x in o if x not in g]; return g+pool[:k]
def numof(g,y):
    bm=BM[y]; return sum(5 if x==bm else 4 for x in g)

G=list(range(200,N-1,2))
G26=[i for i in G if recs[i]["y"]==2026]

def go(base_fn,k,odds=48):
    out={}
    for tag,S in [("all",G),("y26",G26)]:
        seq=[];ev=0;n1s=n2s=0;w1=w2=w0=0
        for i in S:
            A=base_fn(i); B=addp(i+1,base_fn(i+1),k)
            a=numof(A,recs[i]["y"]); b=numof(B,recs[i+1]["y"]); n1s+=a; n2s+=b
            p1=recs[i]["te"] in set(A); p2=recs[i+1]["te"] in set(B)
            seq.append(1 if (p1 or p2) else 0)
            if p1: ev+=odds-a; w1+=1
            elif p2: ev+=odds-a-b; w2+=1
            else: ev+=-(a+b); w0+=1
        n=len(seq); ok=sum(seq); mx=0;cur=0;dist=Counter()
        for v in seq:
            if not v: cur+=1
            else:
                if cur: dist[cur]+=1
                cur=0
            mx=max(mx,cur)
        if cur: dist[cur]+=1
        out[tag]=dict(ok=ok,n=n,p=ok/n*100,miss=n-ok,mx=mx,dist=dict(sorted(dist.items())),
                      av=(n1s+n2s)/(2*n),ev=ev/n,w1=w1,w2=w2,w0=w0)
    return out

print("=== 第1期 hot2 6肖，第2期补 k（肖数=6+k）===")
print("  k  肖数  均码  | 2026 命中     未中 连 | 全量 命中      未中 连 | 每组EV(1:48) | 全量连败分布")
print("-"*112)
R={}
for k in range(2,7):
    r=go(hot2,k); R[k]=r
    a=r["all"]; y=r["y26"]
    print("  %d   %2d肖  %4.2f | %5.2f%%  %2d  %d | %5.2f%%  %3d  %d | %+7.2f      | %s"%(
        k,6+k,a["av"],y["p"],y["miss"],y["mx"],a["p"],a["miss"],a["mx"],a["ev"],a["dist"]))
print()
print("=== 第1期 cold6 6肖（不换热），第2期补 k ===")
R2={}
for k in range(2,7):
    r=go(cold6,k); R2[k]=r
    a=r["all"]; y=r["y26"]
    print("  %d   %2d肖  %4.2f | %5.2f%%  %2d  %d | %5.2f%%  %3d  %d | %+7.2f      | %s"%(
        k,6+k,a["av"],y["p"],y["miss"],y["mx"],a["p"],a["miss"],a["mx"],a["ev"],a["dist"]))
print()
print("=== 2026 那 16 组里，补到几肖能全救回来 ===")
for k in range(2,7):
    a=R[k]["all"]; y=R[k]["y26"]
    print("  补%d（%2d肖）：2026 未中 %d 组   全量未中 %d 组，最长连 %d"%(k,6+k,y["miss"],a["miss"],a["mx"]))
json.dump({"hot":{str(k):v for k,v in R.items()},"cold":{str(k):v for k,v in R2.items()}},
          open("final.json","w"),ensure_ascii=False)
