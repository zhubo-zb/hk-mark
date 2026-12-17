import json, itertools, numpy as np
rows=json.load(open("ao_all.json")); rows.sort(key=lambda r:(int(r["year"]),int(r["period"])))
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]; zi={z:i for i,z in enumerate(ALL)}
zidx=np.array([zi[r["numberList"][6]["shengXiao"]] for r in rows]); n=len(zidx)
years=np.array([int(r["year"]) for r in rows]); dates=[r["lotteryDate"] for r in rows]
pa=np.arange(0,n-1,2); pb=pa+1; yra=years[pa]
CNY=[("2020-01-25","鼠"),("2021-02-12","牛"),("2022-02-01","虎"),("2023-01-22","兔"),
     ("2024-02-10","龙"),("2025-01-29","蛇"),("2026-02-17","马")]
def benm(d):
    z=CNY[0][1]
    for s,zz in CNY:
        if d>=s: z=zz
    return z
bms=[benm(d) for d in dates]

def solve(C0, single, tag, mask_train=None):
    def base(b):
        C=set(C0)
        if b in C: return C
        w=min(C,key=lambda z:single[z]); C.discard(w); C.add(b); return C
    B=[base(bms[i]) for i in range(n)]
    h1=np.array([ALL[zidx[i]] in B[i] for i in range(n)])
    ORDER=[z for z in sorted(ALL,key=lambda z:-single[z])]
    out={}
    for k in range(0,6):
        fill=[]
        for i in range(n):
            s=set(B[i])
            if i in set(pb) and not h1[i-1]:
                s|=set([z for z in ORDER if z not in s][:k])
            fill.append(s)
        h2=np.array([ALL[zidx[i]] in fill[i] for i in range(n)])
        r=(h1[pa]|h2[pb]).mean()
        avg=np.mean([len(s) for s in fill])
        out[k]=(r,avg,h1,h2)
    print(f"\n【{tag}】底组 "+" ".join(sorted(C0,key=ALL.index))+"  补肖序 "+" ".join(ORDER[:6]))
    for k,(r,avg,_,_) in out.items():
        print("  k="+str(k)+"  至少中一期 "+format(r*100,'5.2f')+"%   均 "+format(avg,'.2f')+" 肖")
    return out,B,h1,ORDER

single={z:(zidx==zi[z]).mean() for z in ALL}
out,B,h1,ORDER=solve(set("鼠牛虎兔龙猪"),single,"全样本底组")

print("\n=== 分年（k=2）===")
r2,_,_,h2=out[2]
for y in sorted(set(yra.tolist())):
    m=yra==y
    a=(h1[pa][m]|h1[pb][m]).mean(); b=(h1[pa][m]|h2[pb][m]).mean()
    print("  "+str(y)+": 六肖 "+format(a*100,'5.1f')+"%  ->  补2肖 "+format(b*100,'5.1f')+"%   "+format((b-a)*100,'+.1f'))

print("\n=== 样本外：只用 2020-2023 定底组和补肖序 ===")
tr=np.isin(years,[2020,2021,2022,2023])
best=None;br=0
for c in itertools.combinations(ALL,6):
    s=set(c); h=np.array([ALL[zidx[i]] in s for i in range(n)])
    r=(h[pa][tr[pa]]|h[pb][tr[pb]]).mean()
    if r>br: br=r;best=set(c)
print("  前半最优底组:"," ".join(sorted(best,key=ALL.index)),round(br*100,2))
sg={z:(zidx[tr]==zi[z]).mean() for z in ALL}
ORD2=[z for z in sorted(ALL,key=lambda z:-sg[z])]
print("  前半补肖序:"," ".join(ORD2[:6]))
res={}
def base2(b):
    C=set(best)
    if b in C: return C
    w=min(C,key=lambda z:sg[z]); C.discard(w); C.add(b); return C
B2=[base2(bms[i]) for i in range(n)]
hb1=np.array([ALL[zidx[i]] in B2[i] for i in range(n)])
te=yra>=2024
for k in [0,1,2,3,4]:
    fill=[]
    for i in range(n):
        s=set(B2[i])
        if i in set(pb) and not hb1[i-1]:
            s|=set([z for z in ORD2 if z not in s][:k])
        fill.append(s)
    hb2=np.array([ALL[zidx[i]] in fill[i] for i in range(n)])
    a=(hb1[pa][te]|hb1[pb][te]).mean(); b=(hb1[pa][te]|hb2[pb][te]).mean()
    fa=(hb1[pa]|hb1[pb]).mean(); fb=(hb1[pa]|hb2[pb]).mean()
    res[k]=(a,b,fa,fb,np.mean([len(s) for s in fill]))
    print("  k="+str(k)+": 2024-26 六肖"+format(a*100,'5.2f')+"% -> 补"+format(b*100,'5.2f')+"% ("+format((b-a)*100,'+.1f')+")   全样本 "+format(fa*100,'5.2f')+"%->"+format(fb*100,'5.2f')+"%  均"+format(res[k][4],'.2f')+"肖")

print("\n=== 补肖顺序的稳定性：逐肖单期率（前半 vs 后半）===")
for z in ALL:
    print("  "+z+": 前半"+format(sg[z]*100,'5.2f')+"%  全样本"+format(single[z]*100,'5.2f')+"%")

json.dump({"k":{str(k):{"all":round(v[0]*100,2),"avg":round(v[1],2)} for k,v in out.items()},
           "oos":{str(k):{"y24":round(v[0]*100,2),"y24p":round(v[1]*100,2),
                          "all":round(v[2]*100,2),"allp":round(v[3]*100,2),"avg":round(v[4],2)} for k,v in res.items()},
           "base":" ".join(sorted(set("鼠牛虎兔龙猪"),key=ALL.index)),
           "order":ORDER},open("patch_scan.json","w"),ensure_ascii=False,indent=1)
