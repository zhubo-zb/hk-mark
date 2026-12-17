# -*- coding: utf-8 -*-
import json
from collections import Counter
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IX={x:i for i,x in enumerate(ALL)}
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(d=r["lotteryDate"],y=int(r["year"]),te=r["numberList"][6]["shengXiao"]) for r in ao]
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

print("=== 第1期用换热2、第2期用冷肖 ===")
for k in range(0,4):
    ok=G=both=o1=o2=nn=0
    for i in range(200,N-1,2):
        G+=1
        A=hot2(i); B=cold6(i+1)
        if k>0 and recs[i]["te"] not in set(A): B=addp(i+1,B,k)
        h1=recs[i]["te"] in set(A); h2=recs[i+1]["te"] in set(B)
        if h1 or h2: ok+=1
        if h1 and h2: both+=1
        elif h1: o1+=1
        elif h2: o2+=1
        else: nn+=1
    print(f"  补{k}: {ok}/{G} = {ok/G*100:5.2f}%   都中{both}({both/G*100:.1f}%) 只1 {o1}({o1/G*100:.1f}%) 只2 {o2}({o2/G*100:.1f}%) 都不中{nn}({nn/G*100:.1f}%)")

print("\n=== 第1期用换热2、第2期用冷肖且无条件补k ===")
for k in range(0,3):
    ok=G=both=0
    for i in range(200,N-1,2):
        G+=1
        A=hot2(i); B=cold6(i+1)
        if k>0: B=addp(i+1,B,k)
        h1=recs[i]["te"] in set(A); h2=recs[i+1]["te"] in set(B)
        if h1 or h2: ok+=1
        if h1 and h2: both+=1
    print(f"  补{k}: {ok}/{G} = {ok/G*100:5.2f}%   都中{both}({both/G*100:.1f}%)")

print("\n=== 第1期换热2、第2期冷肖+第1期中时再补1 ===")
ok=G=both=0
for i in range(200,N-1,2):
    G+=1
    A=hot2(i); h1=recs[i]["te"] in set(A)
    B=cold6(i+1)
    if not h1: B=addp(i+1,B,2)
    else: B=addp(i+1,B,1)
    h2=recs[i+1]["te"] in set(B)
    if h1 or h2: ok+=1
    if h1 and h2: both+=1
print(f"  {ok}/{G} = {ok/G*100:.2f}%   都中{both}({both/G*100:.1f}%)")
avg=(sum(6+len(cold6(i+1))-6+(0) for i in range(200,N-1,2)))

print("\n=== 最优组合：第1期中→第2期冷肖+补1；第1期不中→第2期换热2+补2 ===")
ok=G=both=o1=o2=nn=0; tot_shots=0
for i in range(200,N-1,2):
    G+=1
    A=hot2(i); h1=recs[i]["te"] in set(A)
    if h1:
        B=addp(i+1,cold6(i+1),1)
    else:
        B=addp(i+1,hot2(i+1),2)
    h2=recs[i+1]["te"] in set(B)
    tot_shots+=6+len(B)
    if h1 or h2: ok+=1
    if h1 and h2: both+=1
    elif h1: o1+=1
    elif h2: o2+=1
    else: nn+=1
print(f"  总 {ok}/{G} = {ok/G*100:.2f}%  都中{both}({both/G*100:.1f}%) 只1 {o1}({o1/G*100:.1f}%) 只2 {o2}({o2/G*100:.1f}%) 都不中{nn}({nn/G*100:.1f}%)")
print(f"  每期均 {tot_shots/(2*G):.2f} 肖")

print("\n=== 同上但第2期再猛一点：补2 ===")
ok=G=both=o1=o2=nn=0; ts=0
for i in range(200,N-1,2):
    G+=1
    A=hot2(i); h1=recs[i]["te"] in set(A)
    B=addp(i+1,cold6(i+1),2) if h1 else addp(i+1,hot2(i+1),2)
    h2=recs[i+1]["te"] in set(B); ts+=6+len(B)
    if h1 or h2: ok+=1
    if h1 and h2: both+=1
    elif h1: o1+=1
    elif h2: o2+=1
    else: nn+=1
print(f"  总 {ok}/{G} = {ok/G*100:.2f}%  都中{both}({both/G*100:.1f}%) 只1 {o1}({o1/G*100:.1f}%) 只2 {o2}({o2/G*100:.1f}%) 都不中{nn}({nn/G*100:.1f}%)  均 {ts/(2*G):.2f} 肖")
