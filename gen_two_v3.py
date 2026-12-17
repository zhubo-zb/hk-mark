import json
from collections import defaultdict
rows=json.load(open("ao_all.json"))
rows.sort(key=lambda r:(int(r["year"]),int(r["period"])))
seq=[{"y":int(r["year"]),"p":int(r["period"]),"d":r["lotteryDate"],
      "n":r["numberList"][6]["number"],"z":r["numberList"][6]["shengXiao"]} for r in rows]
n=len(seq)

S6=["鼠","虎","兔","龙","猴","猪"]
PLANS=[
 {"id":"A","name":"6肖","c1":S6,"c2":None,"note":"924 组合穷举最高"},
 {"id":"B","name":"6+7","c1":S6,"c2":S6+["马"],"note":"第1期6肖 / 第2期补马"},
 {"id":"C","name":"6+8","c1":S6,"c2":S6+["牛","马"],"note":"第1期6肖 / 第2期补牛马"},
 {"id":"D","name":"7肖","c1":["鼠","虎","兔","龙","马","猴","猪"],"c2":None,"note":"792 组合穷举最高"},
 {"id":"E","name":"8肖","c1":["牛","兔","龙","蛇","马","羊","鸡","狗"],"c2":None,"note":"495 组合穷举最高"},
 {"id":"F","name":"9肖","c1":["鼠","牛","兔","蛇","马","羊","猴","鸡","狗"],"c2":None,"note":"220 组合穷举最高"},
 {"id":"G","name":"10肖","c1":["鼠","牛","兔","龙","蛇","马","羊","猴","鸡","狗"],"c2":None,"note":"66 组合穷举最高"},
]

def build(p):
    S1=set(p["c1"]); S2=set(p["c2"]) if p["c2"] else S1
    o1=[x["z"] in S1 for x in seq]; o2=[x["z"] in S2 for x in seq]
    groups=[]
    for i in range(0,n-1,2):
        a,b=seq[i],seq[i+1]
        k=(1 if o1[i] else 0)+(1 if o2[i+1] else 0)
        groups.append({"y":a["y"],"p1":a["p"],"d1":a["d"][5:],"n1":a["n"],"z1":a["z"],"o1":int(o1[i]),
                       "p2":b["p"],"d2":b["d"][5:],"n2":b["n"],"z2":b["z"],"o2":int(o2[i+1]),"k":k})
    G=len(groups)
    anyc=sum(1 for g in groups if g["k"]>0); two=sum(1 for g in groups if g["k"]==2)
    one=sum(1 for g in groups if g["k"]==1); zero=sum(1 for g in groups if g["k"]==0)
    by=defaultdict(list)
    for g in groups: by[g["y"]].append(g)
    years={}
    for y,arr in by.items():
        t=len(arr); a=sum(1 for x in arr if x["k"]>0); tw=sum(1 for x in arr if x["k"]==2)
        mz=cur=0
        for x in arr:
            if x["k"]==0: cur+=1; mz=max(mz,cur)
            else: cur=0
        years[y]={"t":t,"any":a,"two":tw,"zero":t-a,"r":round(a/t*100,1),"maxzero":mz}
    single=(sum(o1)/n*100+sum(o2)/n*100)/2
    avg_k=len(S1)+ (len(S2)-len(S1))*0  # 平均肖数按实际
    emp=1-sum(o1)/n if p["c2"] else 0
    return {"combo":p["c1"],"combo2":p["c2"],"G":G,"anyc":anyc,"two":two,"one":one,"zero":zero,
            "rate":round(anyc/G*100,2),"single":round(single,2),"years":years,
            "avgK":round(float(len(S1)),2) if not p["c2"] else round(len(S1)+(len(S2)-len(S1))*(1-sum(o1)/n),2),
            "data":{str(y):[[g["p1"],g["d1"],g["n1"],g["z1"],g["o1"],g["p2"],g["d2"],g["n2"],g["z2"],g["o2"],g["k"]] for g in arr] for y,arr in by.items()}}

plans=[]
for p in PLANS:
    d=build(p); d.update({"id":p["id"],"name":p["name"],"note":p["note"]}); plans.append(d)

rhythm={"base":77.70,"afterZero":80.22,"afterZeroN":273,"afterZeroH":219,
        "afterHit":76.95,"afterHitN":950,"afterHitH":731,
        "twoZero":79.63,"twoZeroN":54,"twoZeroH":43,
        "firstHalf":77.45,"secondHalf":77.94}

html=open("_tpl_v3.html",encoding="utf-8").read()
html=html.replace("__DATA__", json.dumps({"plans":plans,"rhythm":rhythm},ensure_ascii=False))
open("六肖两期统计.html","w",encoding="utf-8").write(html)
for p in plans:
    print(p["id"], p["name"], p["rate"], "平均肖数", p["avgK"])
print("size", len(html))
