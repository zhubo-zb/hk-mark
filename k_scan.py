import json, itertools, numpy as np
rows=json.load(open("ao_all.json"))
rows.sort(key=lambda r:(int(r["year"]),int(r["period"])))
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
zi={z:i for i,z in enumerate(ALL)}
zs=np.array([zi[r["numberList"][6]["shengXiao"]] for r in rows])
yr=np.array([int(r["year"]) for r in rows])
n=len(zs)
pairs=np.arange(0,n-1,2)
pa,pb=pairs,pairs+1
years=np.unique(yr)
ymask={y:(yr[pairs]==y) for y in years}
G=len(pairs)

def ev(S):
    m=np.zeros(12,bool); m[[zi[z] for z in S]]=True
    ok=m[zs]
    oka,okb=ok[pa],ok[pb]
    k=oka.astype(int)+okb.astype(int)
    anyg=int((k>0).sum()); two=int((k==2).sum())
    rates=[]
    for y in years:
        sel=ymask[y]
        rates.append((k[sel]>0).sum()/sel.sum())
    return anyg/G*100, ok.mean()*100, min(rates)*100, two/G*100, (G-anyg)/G*100

rows_out=[]
for kk in range(6,12):
    best=None; allr=[]
    for c in itertools.combinations(ALL,kk):
        r=ev(c); allr.append(r[0])
        if best is None or r[0]>best[0]: best=(r[0],r[1],r[2],r[3],r[4],c)
    allr=np.array(allr)
    rows_out.append({"k":kk,"combo":list(best[5]),"any":round(best[0],2),"single":round(best[1],2),
                     "miny":round(best[2],2),"two":round(best[3],2),"zero":round(best[4],2),
                     "ncomb":len(allr),"max":round(allr.max(),2),"min":round(allr.min(),2),
                     "med":round(float(np.median(allr)),2)})
    print(f"k={kk}  最优 {''.join(best[5])}  两期{best[0]:.2f}%  单期{best[1]:.2f}%  最差年{best[2]:.2f}%  双中{best[3]:.2f}%  全空{best[4]:.2f}%  [{len(allr)}组 分布{allr.min():.2f}-{allr.max():.2f} 中位{np.median(allr):.2f}]")

json.dump(rows_out,open("k_scan.json","w"),ensure_ascii=False,indent=1)

# 八肖分年明细
import collections
best8=[r for r in rows_out if r["k"]==8][0]
m=np.zeros(12,bool); m[[zi[z] for z in best8["combo"]]]=True
ok=m[zs]; k=ok[pa].astype(int)+ok[pb].astype(int)
print("\n八肖分年:")
for y in years:
    sel=ymask[y]; print(f"  {y}: {(k[sel]>0).sum()}/{sel.sum()} = {(k[sel]>0).sum()/sel.sum()*100:.1f}%  双中{(k[sel]==2).sum()}  全空{(k[sel]==0).sum()}")
