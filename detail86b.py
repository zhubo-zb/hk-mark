# -*- coding: utf-8 -*-
import json
from collections import Counter
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IX={x:i for i,x in enumerate(ALL)}
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(d=r["lotteryDate"],y=int(r["year"]),p=int(r["period"]),te=r["numberList"][6]["shengXiao"]) for r in ao]
N=len(recs)
def cnt(t):
    c=Counter()
    for r in recs[:t][-10:]: c[r["te"]]+=1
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
    pool=[x for x in sorted(ALL,key=lambda x:(c[x],IX[x])) if x not in g]
    return [x for x in g if x not in hot]+pool[:2]
def addp(t,g,k):
    c=cnt(t); pool=[x for x in sorted(ALL,key=lambda x:(c[x],IX[x])) if x not in g]
    return g+pool[:k]
out=[]
for i in range(200,N-1,2):
    A=hot2(i); h1=recs[i]["te"] in set(A)
    B=addp(i+1,cold6(i+1),2) if h1 else addp(i+1,hot2(i+1),2)
    h2=recs[i+1]["te"] in set(B)
    out.append(dict(r1=recs[i]["d"],p1=recs[i]["p"],a=A,t1=recs[i]["te"],h1=h1,
                    r2=recs[i+1]["d"],p2=recs[i+1]["p"],b=B,t2=recs[i+1]["te"],h2=h2,
                    ok=h1 or h2,y=recs[i]["y"],sw=("冷" if h1 else "换")))
n=len(out);ok=sum(1 for x in out if x["ok"])
both=sum(1 for x in out if x["h1"] and x["h2"]);o1=sum(1 for x in out if x["h1"] and not x["h2"])
o2=sum(1 for x in out if not x["h1"] and x["h2"]);nn=n-both-o1-o2
print("组%d 中%d 未中%d %.2f%%" % (n,ok,n-ok,ok/n*100))
print("都中%d(%.1f%%) 只1 %d(%.1f%%) 只2 %d(%.1f%%) 都不中%d(%.1f%%)" % (both,both/n*100,o1,o1/n*100,o2,o2/n*100,nn,nn/n*100))
print("第1期 %.2f%%  第2期 %.2f%%" % (sum(1 for x in out if x["h1"])/n*100, sum(1 for x in out if x["h2"])/n*100))
yr={}
for x in out: yr.setdefault(x["y"],[0,0]); yr[x["y"]][0]+=1; yr[x["y"]][1]+=x["ok"]
for y in sorted(yr): print(f"  {y} {yr[y][1]}/{yr[y][0]} = {yr[y][1]/yr[y][0]*100:.2f}%")
cur=mx=0
for x in out:
    cur=cur+1 if x["ok"] else 0; mx=max(mx,cur)
print(f"最长连中 {mx}")
# 连败
runs=[];c2=0;s2=None
for i,x in enumerate(out):
    if not x["ok"]:
        if c2==0: s2=i
        c2+=1
    else:
        if c2: runs.append((c2,s2,i-1))
        c2=0
if c2: runs.append((c2,s2,len(out)-1))
runs.sort(reverse=True)
print(f"最长连败 {runs[0][0]} 组  {out[runs[0][1]]['r1']}~{out[runs[0][2]]['r2']}")
# 下期
c=cnt(N); b=BM[recs[-1]["y"]]
o=sorted(ALL,key=lambda x:(c[x],IX[x])); g=[x for x in o if x!=b][:6]
if b not in g: g=g[:5]+[b]
hot=sorted(g,key=lambda x:(-c[x],IX[x]))[:2]
pool=[x for x in sorted(ALL,key=lambda x:(c[x],IX[x])) if x not in g]
g2=[x for x in g if x not in hot]+pool[:2]
def addp_only(gg,k):
    pp=[x for x in sorted(ALL,key=lambda x:(c[x],IX[x])) if x not in gg]
    return gg+pp[:k]
print()
print("下期 %d 第1期6肖(换热2): %s" % (recs[-1]["p"]+1, " ".join(g2)))
print("  若中   -> 第2期 冷肖+补2: %s" % " ".join(addp_only(g,2)))
print("  若不中 -> 第2期 换热2+补2: %s" % " ".join(addp_only(g2,2)))
json.dump(out,open("d86b.json","w"),ensure_ascii=False)
json.dump(dict(yr={str(k):v for k,v in yr.items()},cur=recs[-1]["p"],curd=recs[-1]["d"],
               curte=recs[-1]["te"],mx=mx,both=both,o1=o1,o2=o2,nn=nn,
               nxt=g2,nxt_cold=addp_only(g,2),nxt_hot=addp_only(g2,2),nxt6=g),
          open("d86bmeta.json","w"),ensure_ascii=False)
