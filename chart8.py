# -*- coding: utf-8 -*-
import json
d=json.load(open("h8.json")); rows=d["rows"]; T=d["T"]
seq=[1 if r["pos"]!=9 else 0 for r in rows]
# 滚动 50
W=50; roll=[]
for e in range(W,T+1):
    s=sum(seq[e-W:e]); roll.append(round(s/W*100,2))
# 滚动 100
W2=100; roll2=[]
for e in range(W2,T+1):
    s=sum(seq[e-W2:e]); roll2.append(round(s/W2*100,2))
# 累计
cum=[];acc=0
for i,v in enumerate(seq):
    acc+=v; cum.append(round(acc/(i+1)*100,2))
json.dump(dict(roll=roll,roll2=roll2,cum=cum,n=len(roll)),open("c8.json","w"))
print("roll",len(roll),min(roll),max(roll),"cum_last",cum[-1])
print("roll2",len(roll2),min(roll2),max(roll2))
# 分块
print("dist", {k:v for k,v in d["dd"].items()})
