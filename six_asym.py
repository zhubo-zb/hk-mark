import json, itertools, numpy as np, math
rows=json.load(open("ao_all.json")); rows.sort(key=lambda r:(int(r["year"]),int(r["period"])))
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]; zi={z:i for i,z in enumerate(ALL)}
zs=np.array([zi[r["numberList"][6]["shengXiao"]] for r in rows]); n=len(zs)
pa=np.arange(0,n-1,2); pb=pa+1; G=len(pa)
S6=["鼠","虎","兔","龙","猴","猪"]; S7=["鼠","虎","兔","龙","马","猴","猪"]
S8=["牛","兔","龙","蛇","马","羊","鸡","狗"]; S9=["鼠","牛","兔","蛇","马","羊","猴","鸡","狗"]
def ok(combo):
    m=np.zeros(12,bool); m[[zi[z] for z in combo]]=True; return m[zs]
o6,o7,o8,o9=ok(S6),ok(S7),ok(S8),ok(S9)
first=o6[pa]
res={}
res["基线 两期都用6肖"]=round((o6[pa]|o6[pb]).mean()*100,2)
res["固定 第1期6肖+第2期7肖"]=round((o6[pa]|o7[pb]).mean()*100,2)
res["固定 第1期6肖+第2期8肖"]=round((o6[pa]|o8[pb]).mean()*100,2)
res["条件 空后第2期升7肖"]=round(np.where(first, True, o7[pb]).mean()*100,2)
res["条件 空后第2期升8肖"]=round(np.where(first, True, o8[pb]).mean()*100,2)
res["条件 空后第2期升9肖"]=round(np.where(first, True, o9[pb]).mean()*100,2)
# 平均肖数成本
empt=1-first.mean()
res["_平均每期肖数(条件升7)"]=round(6+empt*1,2)
res["_平均每期肖数(条件升8)"]=round(6+empt*2,2)
res["_平均每期肖数(固定7)"]=round(6.5,2)
# 前后半稳��
h=G//2
cond7=np.where(first, True, o7[pb])
cond8=np.where(first, True, o8[pb])
res["条件升7 前半"]=round(cond7[:h].mean()*100,2)
res["条件升7 后半"]=round(cond7[h:].mean()*100,2)
res["条件升8 前半"]=round(cond8[:h].mean()*100,2)
res["条件升8 后半"]=round(cond8[h:].mean()*100,2)
# 分年
yr=np.array([int(r["year"]) for r in rows])
yra=yr[pa]
for lab,arr in (("条件升7",cond7),("条件升8",cond8)):
    parts=[]
    for y in sorted(set(yra.tolist())):
        sel=yra==y; parts.append(f"{y}:{arr[sel].mean()*100:.1f}")
    res[f"{lab} 分年"]=" ".join(parts)
print(json.dumps(res, ensure_ascii=False, indent=1))
json.dump(res,open("six_asym.json","w"),ensure_ascii=False,indent=1)
