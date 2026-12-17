# -*- coding: utf-8 -*-
import json
from collections import Counter
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
IDX={s:i for i,s in enumerate(ALL)}
ZHI2SX={"子":"鼠","丑":"牛","寅":"虎","卯":"兔","辰":"龙","巳":"蛇","午":"马","未":"羊","申":"猴","酉":"鸡","戌":"狗","亥":"猪"}
LIUHE={"鼠":"牛","牛":"鼠","虎":"猪","猪":"虎","兔":"狗","狗":"兔","龙":"鸡","鸡":"龙","蛇":"猴","猴":"蛇","马":"羊","羊":"马"}
LIUCHONG={"鼠":"马","马":"鼠","牛":"羊","羊":"牛","虎":"猴","猴":"虎","兔":"鸡","鸡":"兔","龙":"狗","狗":"龙","蛇":"猪","猪":"蛇"}
LIUHAI={"鼠":"羊","羊":"鼠","牛":"马","马":"牛","虎":"蛇","蛇":"虎","兔":"龙","龙":"兔","猴":"猪","猪":"猴","鸡":"狗","狗":"鸡"}
SANHE={"鼠":["猴","龙"],"猴":["鼠","龙"],"龙":["鼠","猴"],
       "蛇":["鸡","牛"],"鸡":["蛇","牛"],"牛":["蛇","鸡"],
       "虎":["马","狗"],"马":["虎","狗"],"狗":["虎","马"],
       "猪":["兔","羊"],"兔":["猪","羊"],"羊":["猪","兔"]}

recs=json.load(open("wx_recs.json")); n=len(recs)
BASE=["鼠","牛","虎","兔","龙","猪"]
BMY={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
def bs(r):
    s=set(BASE); s.add(BMY[int(r["year"])]); return s

def anchor(r):
    z=r["z"][1] if len(r["z"])==2 else r["z"]
    return ZHI2SX[z]
ak=[anchor(r) for r in recs]
print("日支锚肖样例:", [(recs[i]["date"], recs[i]["g"]+recs[i]["z"], ak[i], recs[i]["te"]) for i in range(-6,0)])

print("\n=== 单肖命中（日支本肖）===")
hit=sum(1 for i in range(n) if recs[i]["te"]==ak[i])
print(f"  日支本肖 命中{hit}/{n} = {hit/n*100:.2f}%   （12 肖均分 8.33%，按号码权重约 8.4%）")

def grp(te, mode):
    if mode=="self":   return {te}
    if mode=="he":     return {te, LIUHE[te]}
    if mode=="chong":  return {te, LIUCHONG[te]}
    if mode=="sanhe":  return {te, *SANHE[te]}
    if mode=="he_ch":  return {te, LIUHE[te], LIUCHONG[te]}
    if mode=="he_sh":  return {te, LIUHE[te], *SANHE[te]}
    if mode=="he_sh_ch": return {te, LIUHE[te], LIUCHONG[te], *SANHE[te]}
    if mode=="he_sh_ch_hai": return {te, LIUHE[te], LIUCHONG[te], LIUHAI[te], *SANHE[te]}
    if mode=="he_hai": return {te, LIUHE[te], LIUHAI[te]}
    if mode=="sh_ch":  return {te, LIUCHONG[te], *SANHE[te]}

print("\n=== 单期中（当天日支锚）===")
for m in ["self","he","chong","sanhe","he_ch","he_sh","he_sh_ch","he_sh_ch_hai","he_hai","sh_ch"]:
    h=0; sz=0
    for i in range(n):
        g=grp(ak[i],m); sz+=len(g)
        if recs[i]["te"] in g: h+=1
    print(f"  {m:14s} 均{sz/n:5.2f}肖  单期 {h/n*100:5.2f}%   理论≈{sz/n/12*100:5.2f}%")

print("\n=== 两期至少中一期（每期各用自己当天的锚）===")
for m in ["self","he","chong","sanhe","he_ch","he_sh","he_sh_ch","he_sh_ch_hai","sh_ch"]:
    h=0; sz=0
    for i in range(0,n-1,2):
        g1=grp(ak[i],m); g2=grp(ak[i+1],m); sz+=len(g1)+len(g2)
        if recs[i]["te"] in g1 or recs[i+1]["te"] in g2: h+=1
    print(f"  {m:14s} 均{sz/(n-1):5.2f}肖  两期 {h/(n//2)*100:5.2f}%")

print("\n=== 接入基准：第1期基准，空则第2期用当天锚点组 ===")
for m in ["he","chong","sanhe","he_sh","he_sh_ch","he_sh_ch_hai"]:
    h=0; sz=0
    for i in range(0,n-1,2):
        s1=set(bs(recs[i])); s2=set(bs(recs[i+1]))|grp(ak[i+1],m)
        sz+=len(s1)+len(s2)
        if recs[i]["te"] in s1 or recs[i+1]["te"] in s2: h+=1
    print(f"  锚{m:14s} 两期 {h/(n//2)*100:6.2f}%  均{sz/(n-1):5.2f}肖")
