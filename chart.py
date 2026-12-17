import json
from collections import defaultdict
d=json.load(open("how9.json"))
hit=[1 if x["pos"]<9 else 0 for x in d]
n=len(hit)
res=[]
for i in range(0,n-50+1,5):
    seg=hit[i:i+50]; res.append(sum(seg)/50*100)
print("rolling pts", len(res), "min", round(min(res),2), "max", round(max(res),2))
print("first", res[0], "last", res[-1])
yr=defaultdict(lambda:[0,0])
for x in d:
    y=int(x["d1"][:4]); yr[y][0]+=1
    if x["pos"]<9: yr[y][1]+=1
out={}
for k,v in sorted(yr.items()):
    out[str(k)]=[v[1],v[0],round(v[1]/v[0]*100,2)]
print(out)
json.dump({"roll":[round(r,2) for r in res],"yr":out}, open("chartdata.json","w"))
