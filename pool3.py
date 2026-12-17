# -*- coding: utf-8 -*-
"""6 肖 ∩ 38 码池：把 24 码压到多少码，命中掉多少。实测。"""
import json
from collections import Counter
exec(open("pool1.py").read().split("# ---- 统计 ----")[0])
IX={z:i for i,z in enumerate(['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪'])}
ALL=list(IX); BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
def cold6(t):
    c=Counter()
    for r in recs[:t][-10:]: c[r["sz"]]+=1
    o=sorted(ALL,key=lambda x:(c[x],IX[x]))
    b=BM[recs[t]["y"]]; g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    return g
res=dict(full=0,cut=0,nfull=0,ncut=0,kfull=0,kcut=0)
seq=[]
for t in range(12,N):
    g=cold6(t); y=recs[t]["y"]
    pool,_=build_pool(t); ps=set(pool)
    allnum=[n for n in range(1,50) if zod(n,y) in set(g)]
    cut=[n for n in allnum if n in ps]
    sp=recs[t]["sp"]
    res["nfull"]+=len(allnum); res["ncut"]+=len(cut)
    res["full"]+= sp in set(allnum); res["cut"]+= sp in set(cut)
    seq.append((len(allnum),len(cut),sp in set(allnum),sp in set(cut)))
n=len(seq)
print("样本 %d 期"%n)
print("6 肖全押：均 %.2f 码，命中 %d = %.2f%%"%(res["nfull"]/n,res["full"],res["full"]/n*100))
print("6 肖∩池 ：均 %.2f 码，命中 %d = %.2f%%"%(res["ncut"]/n,res["cut"],res["cut"]/n*100))
print("码数减少 %.2f 码，命中掉 %.2f 点"%((res["nfull"]-res["ncut"])/n,
      (res["full"]-res["cut"])/n*100))
print()
# 单独看：池命中但肖没中 / 肖中但池没cut
lost=[x for x in seq if x[2] and not x[3]]
print("因为剪掉池外码而丢掉的命中：%d 期（%.2f%%，占 6 肖全部命中的 %.1f%%）"%(
    len(lost),len(lost)/n*100,len(lost)/res["full"]*100))
print("平均每期多剪掉的码：%.2f"%(sum(a-b for a,b,_,_ in seq)/n))
