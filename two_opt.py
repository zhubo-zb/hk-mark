import json, itertools, math
from collections import defaultdict
rows=json.load(open("ao_all.json"))
rows.sort(key=lambda r:(int(r["year"]),int(r["period"])))
zs=[r["numberList"][6]["shengXiao"] for r in rows]
ys=[int(r["year"]) for r in rows]
n=len(zs)
# 两期分组
pairs=[(i,i+1) for i in range(0,n-1,2)]
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]

def eval_combo(c):
    S=set(c)
    ok=[z in S for z in zs]
    hit=sum(1 for z in zs if z in S)
    k2=k1=0; by=defaultdict(lambda:[0,0]); 
    for a,b in pairs:
        v=ok[a]+ok[b]
        if v==2: k2+=1
        elif v==1: k1+=1
    for a,b in pairs:
        y=ys[a]; by[y][1]+=1
        if ok[a] or ok[b]: by[y][0]+=1
    anyg=k2+k1
    miny=min(h/t for h,t in by.values())
    return anyg/len(pairs)*100, hit/n*100, miny*100, k2/len(pairs)*100

print("=== 六肖 924 组合 · 两期口径 ===")
res=[]
for c in itertools.combinations(ALL,6):
    r=eval_combo(c); res.append((r[0],r[1],r[2],r[3],c))
res.sort(reverse=True)
print("两期最优 Top5:")
for r in res[:5]:
    print(f"  {''.join(r[4])}  两期{r[0]:.2f}% 单期{r[1]:.2f}% 最差年{r[2]:.2f}% 双中{r[3]:.1f}%")
print("单期最优在两期口径下:", [f"{''.join(r[4])} {r[0]:.2f}%" for r in res if set(r[4])=={"龙","兔","虎","牛","鼠","羊"}])
print(f"分布: 最高{res[0][0]:.2f} 最低{res[-1][0]:.2f} 中位{res[len(res)//2][0]:.2f}")
best_six=res[0]

print("\n=== 七肖 792 组合 · 两期口径 ===")
res7=[]
for c in itertools.combinations(ALL,7):
    r=eval_combo(c); res7.append((r[0],r[1],r[2],r[3],c))
res7.sort(reverse=True)
for r in res7[:5]:
    print(f"  {''.join(r[4])}  两期{r[0]:.2f}% 单期{r[1]:.2f}% 最差年{r[2]:.2f}% 双中{r[3]:.1f}%")
print(f"分布: 最高{res7[0][0]:.2f} 最低{res7[-1][0]:.2f} 中位{res7[len(res7)//2][0]:.2f}")

print("\n=== 空组后是否回补（六肖最优组合口径）===")
S=set(best_six[4]); ok=[z in S for z in zs]
pg=[]
for a,b in pairs: pg.append(ok[a] or ok[b])
base=sum(pg)/len(pg)
print(f"基线（组命中率） {base*100:.2f}%")
def cond(prev):
    idx=[i for i in range(1,len(pg)) if pg[i-1]==prev]
    if not idx: return None
    h=sum(1 for i in idx if pg[i])
    # 二项 z
    se=math.sqrt(base*(1-base)/len(idx))
    z=(h/len(idx)-base)/se
    return h,len(idx),h/len(idx)*100,z
for prev,label in [(False,"上一组全空后"),(True,"上一组有中后")]:
    r=cond(prev); print(f"{label}: {r[0]}/{r[1]} = {r[2]:.2f}%  z={r[3]:+.2f}")
# 连续两空后
idx=[i for i in range(2,len(pg)) if not pg[i-1] and not pg[i-2]]
h=sum(1 for i in idx if pg[i]); se=math.sqrt(base*(1-base)/len(idx)); z=(h/len(idx)-base)/se
print(f"连续两空后: {h}/{len(idx)} = {h/len(idx)*100:.2f}%  z={z:+.2f}")
# 连续三空后
idx=[i for i in range(3,len(pg)) if not pg[i-1] and not pg[i-2] and not pg[i-3]]
if idx:
    h=sum(1 for i in idx if pg[i]); se=math.sqrt(base*(1-base)/len(idx)); z=(h/len(idx)-base)/se
    print(f"连续三空后: {h}/{len(idx)} = {h/len(idx)*100:.2f}%  z={z:+.2f}")

print("\n=== 捡漏策略：跳过当前组，等空组后下一组再上 ===")
sel=[i for i in range(1,len(pg)) if not pg[i-1]]
h=sum(1 for i in sel if pg[i])
print(f"只在「上组全空」后出手: {h}/{len(sel)} = {h/len(sel)*100:.2f}%  （出手次数占总组数 {len(sel)/len(pg)*100:.1f}%）")

# 分年前后半稳健性
half=len(pg)//2
for name,rng in [("前半",range(0,half)),("后半",range(half,len(pg)))]:
    # 用全样本最优组合，看前后半
    sh=sum(1 for i in rng if pg[i]); print(f"  {name} {sh}/{len(list(rng))} = {sh/len(list(rng))*100:.2f}%")

print("\n=== 七肖最优落地 ===")
S7=set(res7[0][4]); ok7=[z in S7 for z in zs]; pg7=[ok7[a] or ok7[b] for a,b in pairs]
print(f"{''.join(res7[0][4])} 两期 {sum(pg7)}/{len(pg7)} = {sum(pg7)/len(pg7)*100:.2f}%")

# 保存对比
json.dump({"best6":{"combo":list(best_six[4]),"any":best_six[0],"single":best_six[1],"miny":best_six[2],"two":best_six[3]},
           "best7":{"combo":list(res7[0][4]),"any":res7[0][0],"single":res7[0][1],"miny":res7[0][2],"two":res7[0][3]},
           "top6":[{"combo":list(r[4]),"any":r[0],"single":r[1],"miny":r[2],"two":r[3]} for r in res[:8]],
           "top7":[{"combo":list(r[4]),"any":r[0],"single":r[1],"miny":r[2],"two":r[3]} for r in res7[:8]]},
          open("two_opt.json","w"),ensure_ascii=False)
