import json
from bisect import bisect_left
from collections import defaultdict
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
SEG=[(1,5),(6,9),(10,14),(15,19),(20,24),(25,29),(30,34),(35,39),(40,44),(45,49)]
SZ=[5,4,5,5,5,5,5,5,5,5]
PJ={1:[0,2,3,9],2:[0,1,7,9],3:[0,4,5,7],4:[1,2,3,8],5:[2,3,4,9],6:[0,4,6,7]}
R={0:[12.4,7.6,9.3,12.8,11.7,7.2,8.6,11.4,9.0,10.0],1:[11.8,10.0,10.0,10.7,10.9,9.7,10.9,10.4,6.2,9.5],
   2:[10.2,9.1,9.9,8.8,10.6,9.1,10.9,12.0,6.9,12.4],3:[9.5,11.4,10.0,7.3,6.8,9.5,9.1,11.8,11.8,12.7],
   4:[13.3,11.4,9.2,8.1,7.4,8.1,9.6,10.7,10.3,11.8]}
rows=[];H0=set(range(1,10));H4=set(range(40,50))
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]['sp']
    for j in range(lo,hi):
        r=ao[j]; rows.append(dict(d=r['date'],a=r['sp'],h=h,gh=h//10,gw=h%10,pos=min(j-lo+1,6)))
def base_sel(pos,g):
    b=list(PJ.get(pos,6)); low=min(b,key=lambda i:R[g][i]); t=max(range(10),key=lambda i:R[g][i])
    return b if t in b else [t if i==low else i for i in b]
def codeset(r,mix):
    if mix and r['gh']>=3 and r['gw']<=4: return H0|H4
    out=set()
    for i in base_sel(r['pos'],r['gh']): out|=set(range(SEG[i][0],SEG[i][1]+1))
    return out
N=len(rows);cut=int(N*.6);tr=rows[:cut];va=rows[cut:]
def ev(rr,mix):
    n=len(rr);hit=0;cost=0
    for r in rr:
        s=codeset(r,mix); cost+=len(s); hit+= 1 if r['a'] in s else 0
    return dict(n=n,hr=round(100.0*hit/n,2),k=round(cost/n,2),net=hit*47-cost,per=round((hit*47-cost)/n,2),be=round(100.0*cost/n/47,2))
print('纯底座   ',ev(rows,0),'\n  训练',ev(tr,0),'验证',ev(va,0))
print('混合特例 ',ev(rows,1),'\n  训练',ev(tr,1),'验证',ev(va,1))
def rstat(mix):
    cur=0;err=[];w=0;wc=[]
    for r in rows:
        if r['a'] in codeset(r,mix):
            if cur: err.append(cur);cur=0
            w+=1
        else:
            if w: wc.append(w);w=0
            cur+=1
    m=defaultdict(lambda:[0,0])
    for r in rows: m[r['d'][:7]][1]+=1
    for r in rows:
        if r['a'] in codeset(r,mix): m[r['d'][:7]][0]+=1
    errs=[v[1]-v[0] for v in m.values()]
    return max(err),round(sum(err)/len(err),2),max(wc),round(sum(errs)/len(errs),2)
print('纯底座 连错/月错',rstat(0));print('混合   连错/月错',rstat(1))
cnt=sum(1 for r in rows if r['gh']>=3 and r['gw']<=4)
print('特例覆盖期数',cnt,'/',len(rows))
