import json
from collections import defaultdict, Counter
rows=json.load(open("ao_all.json"))
rows.sort(key=lambda r:(int(r["year"]),int(r["period"])))
S={"龙","兔","虎","牛","鼠","羊"}
seq=[]
for r in rows:
    sp=r["numberList"][6]
    seq.append({"y":int(r["year"]),"p":int(r["period"]),"d":r["lotteryDate"],
                "n":sp["number"],"z":sp["shengXiao"],"ok":sp["shengXiao"] in S})
n=len(seq)

# 不重叠两期分组
groups=[]
for i in range(0,n-1,2):
    a,b=seq[i],seq[i+1]
    k=(1 if a["ok"] else 0)+(1 if b["ok"] else 0)
    groups.append({"a":a,"b":b,"k":k})
G=len(groups)
anyc=sum(1 for g in groups if g["k"]>0)
two=sum(1 for g in groups if g["k"]==2)
one=sum(1 for g in groups if g["k"]==1)
zero=sum(1 for g in groups if g["k"]==0)
print(f"总组数 {G} | 至少中1 {anyc}={anyc/G*100:.2f}% | 双中 {two}={two/G*100:.2f}% | 单中 {one}={one/G*100:.2f}% | 全空 {zero}={zero/G*100:.2f}%")

# 连续段
def longest_run(pred):
    best=cur=0; bestpos=None
    for i,g in enumerate(groups):
        if pred(g):
            cur+=1
            if cur>best: best=cur; bestpos=i-cur+1
        else: cur=0
    return best,bestpos
b1,_=longest_run(lambda g:g["k"]==0); print("最长连续空组",b1)
b2,_=longest_run(lambda g:g["k"]>0); print("最长连续有中组",b2)
b3,_=longest_run(lambda g:g["k"]==2); print("最长连续双中组",b3)

# 空组间隔
gaps=[];last=None
for i,g in enumerate(groups):
    if g["k"]==0:
        if last is not None: gaps.append(i-last)
        last=i
print(f"空组出现 {zero} 次, 间隔 平均{sum(gaps)/len(gaps):.2f}组 中位{sorted(gaps)[len(gaps)//2]} 最大{max(gaps)}")

# 分年
by=defaultdict(lambda:[0,0,0,0])
for g in groups:
    y=g["a"]["y"]; by[y][3]+=1
    if g["k"]>0: by[y][0]+=1
    if g["k"]==2: by[y][1]+=1
    if g["k"]==0: by[y][2]+=1
print("\n分年(组/至少中/双中/全空/率):")
for y in sorted(by):
    a,b,c,t=by[y]; print(f"  {y}: {t}组  至少中{a}={a/t*100:.1f}%  双中{b}={b/t*100:.1f}%  全空{c}={c/t*100:.1f}%")

# 生肖分布（特肖落在六肖）
print("\n当年(2026)特肖频率:")
c26=Counter(x["z"] for x in seq if x["y"]==2026); t26=sum(c26.values())
print(" ".join(f"{k}{v}={v/t26*100:.1f}%" for k,v in c26.most_common()))

json.dump({"G":G,"anyc":anyc,"two":two,"one":one,"zero":zero,
           "groups":[{"p1":g["a"]["p"],"d1":g["a"]["d"][5:],"n1":g["a"]["n"],"z1":g["a"]["z"],"o1":int(g["a"]["ok"]),
                      "p2":g["b"]["p"],"d2":g["b"]["d"][5:],"n2":g["b"]["n"],"z2":g["b"]["z"],"o2":int(g["b"]["ok"]),
                      "k":g["k"],"y":g["a"]["y"]} for g in groups],
           "years":{str(y):v for y,v in by.items()}},
          open("two_data.json","w"),ensure_ascii=False)
print("\nsaved two_data.json")
