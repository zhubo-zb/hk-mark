import json, itertools, numpy as np, math
rows=json.load(open("ao_all.json")); rows.sort(key=lambda r:(int(r["year"]),int(r["period"])))
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]; zi={z:i for i,z in enumerate(ALL)}
zs=np.array([zi[r["numberList"][6]["shengXiao"]] for r in rows]); n=len(zs)
pa=np.arange(0,n-1,2); pb=pa+1; G=len(pa); half=G//2
combos=list(itertools.combinations(ALL,6)); C=len(combos)
okmat=np.zeros((C,n),bool)
for i,c in enumerate(combos):
    m=np.zeros(12,bool); m[[zi[z] for z in c]]=True; okmat[i]=m[zs]
single=okmat.mean(axis=1)
best_i=int((((okmat[:,pa].astype(int)+okmat[:,pb])>0).mean(axis=1)).argmax())
o=okmat[best_i]
BASE=((o[pa]|o[pb])).mean()*100
p1=o[pa].mean(); p2=o[pb].mean(); both=(o[pa]&o[pb]).mean(); emp=(o[pa]|o[pb]).mean()
indep=1-(1-p1)*(1-p2)
S=set(zi[z] for z in combos[best_i])

out={}
out["base"]=round(BASE,2)
out["p1"]=round(p1*100,2); out["p2"]=round(p2*100,2)
out["indep"]=round(indep*100,2); out["emp"]=round(emp*100,2)
out["corr_gain"]=round((emp-indep)*100,2)
out["both"]=round(both*100,2)
out["single_max"]=round(single.max()*100,2)
out["ceil_indep_max"]=round((1-(1-single.max())**2)*100,2)
out["ceil_total"]=round((1-(1-single.max())**2)*100+(emp-indep)*100,2)

def two_cond(rule):
    hit=0
    for a,b in zip(pa,pb):
        if o[a]: hit+=1; continue
        hit += 1 if zs[b] in rule(int(zs[a])) else 0
    return hit/G*100
out["cond_complement"]=round(two_cond(lambda z: set(range(12))-S),2)
out["cond_same"]=round(two_cond(lambda z: S),2)
for k in (0,1,2,3,6):
    out[f"cond_off{k}"]=round(two_cond(lambda z,k=k: {(z+k+t)%12 for t in range(6)}),2)

# 前半/后半稳健：条件规则在前后半各自
def two_cond_sub(rule, sl):
    hit=0; tot=0
    for a,b in zip(pa,pb):
        if not (sl.start<=a<sl.stop): continue
        tot+=1
        if o[a]: hit+=1; continue
        hit += 1 if zs[b] in rule(int(zs[a])) else 0
    return hit/tot*100
sl=slice(0,half)
out["cond_complement_h1"]=round(two_cond_sub(lambda z: set(range(12))-S, sl),2)
out["cond_complement_h2"]=round(two_cond_sub(lambda z: set(range(12))-S, slice(half,G)),2)
out["cond_off1_h1"]=round(two_cond_sub(lambda z: {(z+1+t)%12 for t in range(6)}, sl),2)
out["cond_off1_h2"]=round(two_cond_sub(lambda z: {(z+1+t)%12 for t in range(6)}, slice(half,G)),2)
json.dump(out, open("six_push.json","w"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
