import json, numpy as np
rows=json.load(open("ao_all.json")); rows.sort(key=lambda r:(int(r["year"]),int(r["period"])))
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]; zi={z:i for i,z in enumerate(ALL)}
n=len(rows); spec=np.array([zi[r["numberList"][6]["shengXiao"]] for r in rows])
years=np.array([int(r["year"]) for r in rows]); dates=[r["lotteryDate"] for r in rows]
pa=np.arange(0,n-1,2); pb=pa+1; yra=years[pa]
CNY=[("2020-01-25","鼠"),("2021-02-12","牛"),("2022-02-01","虎"),("2023-01-22","兔"),
     ("2024-02-10","龙"),("2025-01-29","蛇"),("2026-02-17","马")]
def benm(d):
    z=CNY[0][1]
    for s,zz in CNY:
        if d>=s: z=zz
    return z
bidx=np.array([zi[benm(d)] for d in dates])
C0=set("鼠牛虎兔龙猪")
M={"鼠":[7,19,31,43],"牛":[6,18,30,42],"虎":[5,17,29,41],"兔":[4,16,28,40],
   "龙":[3,15,27,39],"蛇":[2,14,26,38],"马":[1,13,25,37,49],"羊":[12,24,36,48],
   "猴":[11,23,35,47],"鸡":[10,22,34,46],"狗":[9,21,33,45],"猪":[8,20,32,44]}
def series(cf):
    h=np.array([ALL[spec[i]] in cf(i) for i in range(n)])
    return h
h6=series(lambda i: C0)
hnew=series(lambda i: C0|{ALL[bidx[i]]})
h7=series(lambda i: C0|{"马"})
h8=series(lambda i: C0|{"马","猴"})
def rate(h,mask=None):
    return float((h[pa]|h[pb]).mean()) if mask is None else float((h[pa][mask]|h[pb][mask]).mean())
out={}
out["ladder"]=[("6.00",6.00,rate(h6)),("6.27",6.27,rate(hnew)),("7.00",7.00,rate(h7)),("8.00",8.00,rate(h8))]
out["years"]=[]
for y in sorted(set(yra.tolist())):
    m=yra==y
    out["years"].append([y,round(rate(h6,m)*100,1),round(rate(hnew,m)*100,1),round(rate(h7,m)*100,1)])
G=len(pa)
out["rolling"]=[]
for s in range(0,G,100):
    e=min(s+100,G); idx=np.arange(s,e)
    out["rolling"].append([int(yra[s]),round(float((h6[pa][idx]|h6[pb][idx]).mean())*100,1),
                           round(float((hnew[pa][idx]|hnew[pb][idx]).mean())*100,1),
                           round(float((h7[pa][idx]|h7[pb][idx]).mean())*100,1)])
d2=int(((hnew[pa])&(hnew[pb])).sum()); m1=int(((hnew[pa]^hnew[pb])).sum()); e0=int((~hnew[pa]&~hnew[pb]).sum())
out["split"]=[d2,m1,e0]
out["pool"]={z:len(M[z]) for z in ALL}
out["poolnums"]={z:M[z] for z in ALL}
json.dump(out,open("viz_data.json","w"),ensure_ascii=False)
print(json.dumps(out,ensure_ascii=False)[:1200])
print("\n拆分:",d2,m1,e0,"合计",d2+m1+e0)
