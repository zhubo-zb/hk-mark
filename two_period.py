import json
from collections import defaultdict
rows=json.load(open("ao_all.json"))
rows.sort(key=lambda r:(int(r["year"]),int(r["period"])))
S={"龙","兔","虎","牛","鼠","羊"}
seq=[]
for r in rows:
    sp=r["numberList"][6]
    seq.append({"y":int(r["year"]),"p":int(r["period"]),"d":r["lotteryDate"],
                "n":sp["number"],"z":sp["shengXiao"],"ok":sp["shengXiao"] in S})
ok=[x["ok"] for x in seq]; n=len(ok)
p=sum(ok)/n
print(f"六肖单期命中率 {p*100:.2f}%  (n={n})")

def roll(k, need):
    """滚动 k 期窗口，need='all'/'any'"""
    cnt=0; tot=0
    for i in range(n-k+1):
        w=ok[i:i+k]; tot+=1
        if need=="all" and all(w): cnt+=1
        elif need=="any" and any(w): cnt+=1
    return cnt, tot

def block(k, need):
    """不重叠分组"""
    cnt=0; tot=0
    for i in range(0, n-k+1, k):
        w=ok[i:i+k]; tot+=1
        if need=="all" and all(w): cnt+=1
        elif need=="any" and any(w): cnt+=1
    return cnt, tot

print("\n=== 滚动窗口（相邻k期）===")
for k in (2,3,4):
    a,ta=roll(k,"all"); b,tb=roll(k,"any")
    print(f"k={k}: 全都中 {a}/{ta}={a/ta*100:.2f}% | 至少中1期 {b}/{tb}={b/tb*100:.2f}%")
    print(f"      理论: 全中{p**k*100:.2f}%  至少1中{(1-(1-p)**k)*100:.2f}%")

print("\n=== 不重叠分组（1-2/3-4/... 实际下注口径）===")
for k in (2,3,4):
    a,ta=block(k,"all"); b,tb=block(k,"any")
    print(f"k={k}: 组内全中 {a}/{ta}={a/ta*100:.2f}% | 组内至少中1期 {b}/{tb}={b/tb*100:.2f}%（共{ta}组）")

# 两期都中的分布：连续多久出现一次
print("\n=== 两期全中（连中2期）出现间隔 ===")
gaps=[]; last=None; run=0
for i in range(n-1):
    if ok[i] and ok[i+1]:
        if last is not None: gaps.append(i-last)
        last=i
print(f"出现次数 {len(gaps)}，平均每 {sum(gaps)/len(gaps):.1f} 期一次，最长空档 {max(gaps)} 期")

# 两期都不中：最长连续多久（连续串）
print("\n=== 两期都不中的最长连续段 ===")
def longest_none(k):
    best=0; cur=0
    for i in range(0,n-k+1):
        if not any(ok[i:i+k]): cur+=1; best=max(best,cur)
        else: cur=0
    return best
for k in (2,3):
    print(f"k={k} 期全空最长连续 {longest_none(k)} 组")

# 分年：两期不重叠 至少中1
print("\n=== 分年（两期一组，至少中1期）===")
by=defaultdict(lambda:[0,0])
for i in range(0,n-1,2):
    y=seq[i]["y"]; w=ok[i:i+2]
    by[y][1]+=1
    if any(w): by[y][0]+=1
print(" ".join(f"{y}:{h}/{t}={h/t*100:.1f}%" for y,(h,t) in sorted(by.items())))

# 最近10组两期配对
print("\n=== 最近20期按两期分组 ===")
start=n-20 if n%2==0 else n-21
for i in range(n-20,n-1,2):
    a,b=seq[i],seq[i+1]
    print(f"{a['p']}期{a['n']}{a['z']}{'✓' if a['ok'] else '×'} + {b['p']}期{b['n']}{b['z']}{'✓' if b['ok'] else '×'} -> {'中' if (a['ok'] or b['ok']) else '空'} {('[双中]' if a['ok'] and b['ok'] else '')}")

# 十肖对照
S10={"马","蛇","龙","兔","虎","牛","鼠","狗","猴","羊"}
ok10=[x["z"] in S10 for x in seq]; p10=sum(ok10)/len(ok10)
print(f"\n十肖单期 {p10*100:.2f}% → 两期至少中1期理论 {(1-(1-p10)**2)*100:.2f}%")
c=t=0
for i in range(0,n-1,2):
    t+=1
    if ok10[i] or ok10[i+1]: c+=1
print(f"十肖两期一组实测至少中1期 {c}/{t}={c/t*100:.2f}%")
