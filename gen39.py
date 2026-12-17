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
        r=ao[j]; rows.append(dict(d=r['date'],a=r['sp'],pos=min(j-lo+1,6)))
N=len(rows); cut=int(N*0.6); tr=rows[:cut]; va=rows[cut:]
def hitseg(rr,i): return sum(1 for r in rr if SEG[i][0]<=r['a']<=SEG[i][1])
def ev(rr,picks):
    n=len(rr); hit=0; cost=0
    for r in rr:
        for i in picks[r['pos']]: pass
    hit=sum(1 for r in rr if any(SEG[i][0]<=r['a']<=SEG[i][1] for i in picks[r['pos']]))
    cost=sum(sum(SZ[i] for i in picks[r['pos']]) for r in rr)
    return dict(n=n,hit=hit,hr=round(100.0*hit/n,2),k=round(cost/n,2),net=hit*47-cost,per=round((hit*47-cost)/n,2),be=round(100.0*cost/n/47,2))
P={}
for p in range(1,7):
    rp=[r for r in rows if r['pos']==p]; tp=[r for r in tr if r['pos']==p]; vp=[r for r in va if r['pos']==p]
    nt=len(tp); sc=[hitseg(tp,i)/nt for i in range(10)]
    order=sorted(range(10),key=lambda i:-sc[i])
    sel=[i for i in order if sc[i]>SZ[i]/47][:4]
    if len(sel)<4: sel=order[:4]
    P[p]=sel
    print('pos%d 训练命中:'%p,' '.join('%s %.1f'%(NM[i],100*sc[i]) for i in range(10)))
    print('   选:',[NM[i] for i in sel],'%d码'%sum(SZ[i] for i in sel))
    if vp: print('   验证实测 %.2f%% 保本%.2f%%'%(100.0*sum(1 for r in vp if any(SEG[i][0]<=r['a']<=SEG[i][1] for i in sel))/len(vp), 100.0*sum(SZ[i] for i in sel)/47))
print()
print('组合 全样本',ev(rows,P)); print('组合 训练',ev(tr,P)); print('组合 验证',ev(va,P))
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
    cost=sum(SZ[i] for i in P[r['pos']])
    if any(SEG[i][0]<=r['a']<=SEG[i][1] for i in P[r['pos']]): m[k][0]+=1
errs=[v[1]-v[0] for v in m.values()]
print('最长连错%d 平均%.2f 最长连中%d | 平均月错%.2f 最差月错%d'%(max(err),sum(err)/len(err),max(wc),sum(errs)/len(errs),max(errs)))
print('亏月',sum(1 for r_ in [0] for v in m.values() if v[0]*47-v[1]*0<0))
lose=0
for k,v in m.items():
    cost=sum(sum(SZ[i] for i in P[p_['pos']]) for p_ in [] )
print()
for p in range(1,7):
    sel=P[p]; codes=[]
    for i in sel:
        codes+=list(range(SEG[i][0],SEG[i][1]+1))
    print('pos%d'%p,[NM[i] for i in sel],sum(SZ[i] for i in sel),'码:',','.join('%02d'%c for c in sorted(codes)))
json.dump(dict(P={str(k):v for k,v in P.items()}),open('p33.json','w'),ensure_ascii=False,default=int)
