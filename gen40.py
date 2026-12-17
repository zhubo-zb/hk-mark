import json
from bisect import bisect_left
from collections import defaultdict
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
SEG=[(1,5),(6,9),(10,14),(15,19),(20,24),(25,29),(30,34),(35,39),(40,44),(45,49)]
SZ=[5,4,5,5,5,5,5,5,5,5]
NM=['01-05','06-09','10-14','15-19','20-24','25-29','30-34','35-39','40-44','45-49']
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    for j in range(lo,hi):
        r=ao[j]; rows.append(dict(d=r['date'],y=r['date'][:4],a=r['sp'],pos=min(j-lo+1,6)))
N=len(rows); cut=int(N*0.6); tr=rows[:cut]; va=rows[cut:]
YS=sorted({r['y'] for r in rows})
def hits(rr,i): return sum(1 for r in rr if SEG[i][0]<=r['a']<=SEG[i][1])
P={};STAB={}
for p in range(1,7):
    rp=[r for r in rows if r['pos']==p]
    stable=[]; info=[]
    for i in range(10):
        ok=0;ny=0
        for y in YS:
            ry=[r for r in rp if r['y']==y]
            if len(ry)<20: continue
            ny+=1
            if hits(ry,i)/len(ry) > SZ[i]/49: ok+=1
        lift=(hits(rp,i)/len(rp))/(SZ[i]/49)
        info.append((i,ok,ny,round(lift,3)))
        if ny>=6 and ok>=5: stable.append(i)
    STAB[p]=info
    sel=sorted(stable,key=lambda i:-hits(rp,i)/len(rp))[:4] if len(stable)>=4 else None
    if sel is None:
        sel=sorted(range(10),key=lambda i:-(hits(rp,i)/len(rp)-SZ[i]/47))[:4]
    P[p]=sel
    print('pos%d 稳定段(%d):'%(p,len(stable)),[ (NM[i],'%d/%d'%(ok,ny),lift) for i,ok,ny,lift in info if i in stable])
    print('   选',[NM[i] for i in sel],sum(SZ[i] for i in sel),'码')
def ev(rr,picks):
    n=len(rr); hit=sum(1 for r in rr if any(SEG[i][0]<=r['a']<=SEG[i][1] for i in picks[r['pos']]))
    cost=sum(sum(SZ[i] for i in picks[r['pos']]) for r in rr)
    return dict(n=n,hit=hit,hr=round(100.0*hit/n,2),k=round(cost/n,2),net=hit*47-cost,per=round((hit*47-cost)/n,2),be=round(100.0*cost/n/47,2))
print();print('全样本',ev(rows,P));print('训练',ev(tr,P));print('验证',ev(va,P))
for p in range(1,7):
    vp=[r for r in va if r['pos']==p]
    hh=sum(1 for r in vp if any(SEG[i][0]<=r['a']<=SEG[i][1] for i in P[p]))
    print('  pos%d 验证 %.2f%% 保本 %.2f%%  n=%d'%(p,100.0*hh/len(vp),100.0*sum(SZ[i] for i in P[p])/47,len(vp)))
cur=0;err=[];w=0;wc=[]
for r in rows:
    if any(SEG[i][0]<=r['a']<=SEG[i][1] for i in P[r['pos']]):
        if cur: err.append(cur);cur=0
        w+=1
    else:
        if w: wc.append(w);w=0
        cur+=1
if cur: err.append(cur)
m=defaultdict(lambda:[0,0])
for r in rows:
    k=r['d'][:7]; m[k][1]+=1
    if any(SEG[i][0]<=r['a']<=SEG[i][1] for i in P[r['pos']]): m[k][0]+=1
errs=[v[1]-v[0] for v in m.values()]
lose=0
for k,v in m.items():
    cost=0
print('最长连错%d 平均%.2f 最长连中%d | 平均月错%.2f 最差月错%d'%(max(err),sum(err)/len(err),max(wc),sum(errs)/len(errs),max(errs)))
print()
for p in range(1,7):
    codes=sorted(sum([list(range(SEG[i][0],SEG[i][1]+1)) for i in P[p]],[]))
    print('pos%d %d码: %s'%(p,len(codes),','.join('%02d'%c for c in codes)))
json.dump(dict(P={str(k):v for k,v in P.items()},stab={str(k):v for k,v in STAB.items()}),open('p34.json','w'),ensure_ascii=False,default=int)
