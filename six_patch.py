import json, itertools, numpy as np
rows=json.load(open("ao_all.json")); rows.sort(key=lambda r:(int(r["year"]),int(r["period"])))
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]; zi={z:i for i,z in enumerate(ALL)}
zs=np.array([zi[r["numberList"][6]["shengXiao"]] for r in rows]); n=len(zs)
pa=np.arange(0,n-1,2); pb=pa+1; G=len(pa)
S6=["鼠","虎","兔","龙","猴","猪"]
def ok(c):
    m=np.zeros(12,bool); m[[zi[z] for z in c]]=True; return m[zs]
o6=ok(S6); first=o6[pa]; emp=~first
print(f"第1期（六肖）命中 {first.mean()*100:.2f}%  空 {emp.mean()*100:.2f}%")

print("\n=== 第2期只加 1 个肖（六肖原班 + 补位）===")
rows_out=[]
for x in ALL:
    if x in S6: continue
    S=S6+[x]; o=ok(S)
    r=(first|o[pb]).mean()*100
    r_empty=o[pb][emp].mean()*100
    rows_out.append((r,x,r_empty))
rows_out.sort(reverse=True)
for r,x,re_ in rows_out:
    print(f"  补 {x}: 两期 {r:.2f}%   （空后第2期命中 {re_:.2f}%）")

print("\n=== 第2期加 2 个肖（8 肖）Top6 ===")
res=[]
for pair in itertools.combinations([x for x in ALL if x not in S6],2):
    S=S6+list(pair); r=(first|ok(S)[pb]).mean()*100
    res.append((r,"+".join(pair)))
res.sort(reverse=True)
for r,p_ in res[:6]: print(f"  {p_}: {r:.2f}%")

print("\n=== 第2期加 3 个肖（9 肖）Top4 ===")
res=[]
for tr in itertools.combinations([x for x in ALL if x not in S6],3):
    S=S6+list(tr); r=(first|ok(S)[pb]).mean()*100
    res.append((r,"+".join(tr)))
res.sort(reverse=True)
for r,p_ in res[:4]: print(f"  {p_}: {r:.2f}%")

print("\n=== 推荐方案的分年与稳定性 ===")
S7=S6+["马"]; o7=ok(S7)
cond=(first|o7[pb])
yr=np.array([int(r["year"]) for r in rows])[pa]
for y in sorted(set(yr.tolist())):
    sel=yr==y
    print(f"  {y}: {cond[sel].mean()*100:.1f}%  ({cond[sel].sum()}/{sel.sum()})")
h=G//2
print(f"  前半 {cond[:h].mean()*100:.2f}%  后半 {cond[h:].mean()*100:.2f}%")
print(f"  平均每期肖数 6 + {emp.mean():.2f} = {6+emp.mean():.2f}")
