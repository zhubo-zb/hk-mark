import json
from bisect import bisect_left
from collections import defaultdict, Counter
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
SEG=[(1,5),(6,9),(10,14),(15,19),(20,24),(25,29),(30,34),(35,39),(40,44),(45,49)]
SZ=[5,4,5,5,5,5,5,5,5,5]
NM=['01-05','06-09','10-14','15-19','20-24','25-29','30-34','35-39','40-44','45-49']
PJ={1:[0,2,3,9],2:[0,1,7,9],3:[0,4,5,7],4:[1,2,3,8],5:[2,3,4,9],6:[0,4,6,7]}
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]['sp']
    for j in range(lo,hi):
        r=ao[j]; rows.append(dict(d=r['date'],a=r['sp'],pos=min(j-lo+1,6),gh=h//10,h=h))
N=len(rows); cut=int(N*0.6); tr=rows[:cut]; va=rows[cut:]
def inseg(a,i): return SEG[i][0]<=a<=SEG[i][1]
def rate(rr,g,i):
    rt=[r for r in rr if r['gh']==g]
    if not rt: return 0.5*SZ[i]/49
    return sum(1 for r in rt if inseg(r['a'],i))/len(rt)
# 训练段：各港头对 10 段的命中率（用于规则）
R={g:{i:rate(tr,g,i) for i in range(10)} for g in range(5)}
for g in range(5):
    print('港%d头 训练段命中:'%g,' '.join('%s%.1f'%(NM[i],100*R[g][i]) for i in range(10)))
def pick(r,mode):
    base=list(PJ[r['pos']]); g=r['gh']
    if mode=='base': return base
    low=min(base,key=lambda i:R[g][i]); out=[i for i in range(10) if i not in base]
    high=max(out,key=lambda i:R[g][i])
    if mode=='A':
        return [high if i==low else i for i in base] if R[g][high]>R[g][low] else base
    if mode=='B':
        top1=max(range(10),key=lambda i:R[g][i])
        if top1 not in base: return [top1 if i==low else i for i in base]
        return base
    if mode=='C':
        out2=sorted(out,key=lambda i:-R[g][i])[:2]; lows=sorted(base,key=lambda i:R[g][i])[:2]
        base2=[x for x in base if x not in lows]+[h for h,k in zip(out2,lows) if R[g][h]>R[g][k]]
        return base2
def ev(rr,mode):
    n=len(rr); hit=0;cost=0
    for r in rr:
        s=pick(r,mode); hit+= 1 if any(inseg(r['a'],i) for i in s) else 0
        cost+=sum(SZ[i] for i in s)
    return dict(n=n,hr=round(100.0*hit/n,2),k=round(cost/n,2),net=hit*47-cost,per=round((hit*47-cost)/n,2),be=round(100.0*cost/n/47,2))
for m in ['base','A','B','C']:
    print(m,'全',ev(rows,m),'\n   训练',ev(tr,m),'验证',ev(va,m))
def rstat(mode):
    cur=0;err=[];w=0;wc=[]
    for r in rows:
        s=pick(r,mode)
        if any(inseg(r['a'],i) for i in s):
            if cur: err.append(cur);cur=0
            w+=1
        else:
            if w: wc.append(w);w=0
            cur+=1
    m2=defaultdict(lambda:[0,0])
    for r in rows: m2[r['d'][:7]][1]+=1
    for r in rows:
        if any(inseg(r['a'],i) for i in pick(r,mode)): m2[r['d'][:7]][0]+=1
    errs=[v[1]-v[0] for v in m2.values()]
    return max(err),round(sum(err)/len(err),2),max(wc),round(sum(errs)/len(errs),2)
for m in ['base','A','B','C']:
    print(m,'连错/月错',rstat(m))
# 今天
r=rows[-1]; print('\n最近一期',r['d'],r['p'] if 'p' in r else '', '港头',r['gh'],'pos',r['pos'],'实开',r['a'])
print('base',[NM[i] for i in pick(r,'base')],'A',[NM[i] for i in pick(r,'A')],'B',[NM[i] for i in pick(r,'B')])
BG={'R':{str(g):{str(i):R[g][i] for i in range(10)} for g in range(5)}}
json.dump(BG,open('p35.json','w'),ensure_ascii=False)
