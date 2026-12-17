import json
from collections import Counter, defaultdict

rows = json.load(open("ao_all.json"))
# 转成 (year, period) 排序升序
def key(r): return (int(r["year"]), int(r["period"]))
rows = sorted(rows, key=key)
print("总期数", len(rows), rows[0]["lotteryDate"], "->", rows[-1]["lotteryDate"])

data=[]
for r in rows:
    nl = r["numberList"]
    sp = nl[6]
    data.append({"y":int(r["year"]),"p":int(r["period"]),"d":r["lotteryDate"],
                 "tc":sp["number"],"zx":sp["shengXiao"],
                 "nums":[x["number"] for x in nl[:6]]})
yc = Counter(d["y"] for d in data)
print("年份分布", dict(sorted(yc.items())))

def rate(combo, label):
    s=set(combo); hit=sum(1 for d in data if d["zx"] in s)
    n=len(data)
    print(f"\n【{label}】{''.join(combo)}  命中 {hit}/{n} = {hit/n*100:.2f}%")
    by=defaultdict(lambda:[0,0])
    for d in data:
        by[d["y"]][1]+=1
        if d["zx"] in s: by[d["y"]][0]+=1
    yr=[]
    for y in sorted(by):
        h,t=by[y]; yr.append(f"{y}:{h}/{t}={h/t*100:.1f}%")
    print("  分年 " + " ".join(yr))
    # 最近30期
    tail=data[-30:]
    print("  最近10期:", " ".join(f"{d['p']}期{d['tc']}{d['zx']}{'✓' if d['zx'] in s else '×'}" for d in tail[-10:]))
    # 当前连中/连不中
    cur=None; cnt=0
    for d in reversed(data):
        ok = d["zx"] in s
        if cur is None: cur=ok; cnt=1
        elif ok==cur: cnt+=1
        else: break
    print(f"  当前{'连中' if cur else '连不中'} {cnt} 期")
    return hit/n*100

# 全样本穷举最优/最稳（复现）
import itertools
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
best=(None,-1); worst_year_best=(None,-1,None)
res=[]
for combo in itertools.combinations(ALL,6):
    s=set(combo)
    hit=sum(1 for d in data if d["zx"] in s); n=len(data)
    r=hit/n
    by=defaultdict(lambda:[0,0])
    for d in data:
        by[d["y"]][1]+=1
        if d["zx"] in s: by[d["y"]][0]+=1
    miny=min(h/t for h,t in by.values())
    res.append((r,miny,combo))
    if r>best[1]: best=(combo,r)
    if miny>worst_year_best[1]: worst_year_best=(combo,miny,r)
res.sort(reverse=True)
print("\n=== 924 组合复现 ===")
print("最高:", "".join(best[0]), f"{best[1]*100:.2f}%")
print("最差年最稳:", "".join(worst_year_best[0]), f"全样本{worst_year_best[2]*100:.2f}% 最差年{worst_year_best[1]*100:.2f}%")
print("分布 最高%.2f 最低%.2f" % (res[0][0]*100, res[-1][0]*100))

rate(list(best[0]), "全样本最优")
rate(list(worst_year_best[0]), "最差年最稳")
rate(["龙","兔","虎","牛","鼠","羊"], "历史最优(旧口径)")
rate(["龙","兔","虎","鼠","猪","羊"], "历史最稳(旧口径)")
