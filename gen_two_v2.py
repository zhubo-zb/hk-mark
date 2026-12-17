import json
from collections import defaultdict
rows=json.load(open("ao_all.json"))
rows.sort(key=lambda r:(int(r["year"]),int(r["period"])))
seq=[{"y":int(r["year"]),"p":int(r["period"]),"d":r["lotteryDate"],
      "n":r["numberList"][6]["number"],"z":r["numberList"][6]["shengXiao"]} for r in rows]
n=len(seq)

PLANS=[
 {"id":"A","name":"六肖","combo":["鼠","虎","兔","龙","猴","猪"],"note":"924 组合穷举最高"},
 {"id":"B","name":"七肖","combo":["鼠","虎","兔","龙","马","猴","猪"],"note":"792 组合穷举最高"},
 {"id":"C","name":"八肖","combo":["牛","兔","龙","蛇","马","羊","鸡","狗"],"note":"495 组合穷举最高"},
 {"id":"D","name":"九肖","combo":["鼠","牛","兔","蛇","马","羊","猴","鸡","狗"],"note":"220 组合穷举最高"},
 {"id":"E","name":"十肖","combo":["鼠","牛","兔","龙","蛇","马","羊","猴","鸡","狗"],"note":"66 组合穷举最高"},
 {"id":"F","name":"六肖原","combo":["龙","兔","虎","牛","鼠","羊"],"note":"单期口径最优 51.84%"},
]

def build(combo):
    S=set(combo); ok=[x["z"] in S for x in seq]
    groups=[]
    for i in range(0,n-1,2):
        a,b=seq[i],seq[i+1]
        k=(1 if ok[i] else 0)+(1 if ok[i+1] else 0)
        groups.append({"y":a["y"],"p1":a["p"],"d1":a["d"][5:],"n1":a["n"],"z1":a["z"],"o1":int(ok[i]),
                       "p2":b["p"],"d2":b["d"][5:],"n2":b["n"],"z2":b["z"],"o2":int(ok[i+1]),"k":k})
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
    single=sum(1 for v in ok if v)/n*100
    return {"combo":combo,"G":G,"anyc":anyc,"two":two,"one":one,"zero":zero,
            "rate":round(anyc/G*100,2),"single":round(single,2),"years":years,
            "data":{str(y):[[g["p1"],g["d1"],g["n1"],g["z1"],g["o1"],g["p2"],g["d2"],g["n2"],g["z2"],g["o2"],g["k"]] for g in arr] for y,arr in by.items()}}

plans=[]
for p in PLANS:
    d=build(p["combo"]); d.update({"id":p["id"],"name":p["name"],"note":p["note"]}); plans.append(d)

rhythm={"base":77.70,"afterZero":80.22,"afterZeroN":273,"afterZeroH":219,
        "afterHit":76.95,"afterHitN":950,"afterHitH":731,
        "twoZero":79.63,"twoZeroN":54,"twoZeroH":43,
        "threeZero":72.73,"threeZeroN":11,"threeZeroH":8,
        "firstHalf":77.45,"secondHalf":77.94}

html = open("_tpl_v2.html",encoding="utf-8").read()
html = html.replace("__DATA__", json.dumps({"plans":plans,"rhythm":rhythm},ensure_ascii=False))
open("六肖两期统计.html","w",encoding="utf-8").write(html)
print("written", len(html))
for p in plans: print(p["id"], "".join(p["combo"]), p["rate"], "单期", p["single"])
