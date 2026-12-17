import json
from bisect import bisect_left
from collections import defaultdict
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    for j in range(lo,hi):
        r=ao[j]; rows.append(dict(d=r['date'],a=r['sp'],p=r['period'],pos=min(j-lo+1,6)))
N=len(rows); cut=int(N*0.6); tr=rows[:cut]; va=rows[cut:]
def st(rr,lo,hi,k):
    n=len(rr); hit=sum(1 for r in rr if lo<=r['a']<=hi)
    cost=n*k; net=hit*47-cost
    return 'n=%d 中%d %.2f%% 码%d 保本%.2f 随机%.2f 净%+d 每期%+.2f'%(n,hit,100.0*hit/n,k,100.0*k/47,100.0*k/49,net,net/n)
for lo,hi,k,nm in [(1,9,9,'0头整段 01-09'),(1,5,5,'前半 01-05'),(6,9,4,'后半 06-09')]:
    print(nm,'|全',st(rows,lo,hi,k))
    print('      |训练',st(tr,lo,hi,k),'|验证',st(va,lo,hi,k))
print()
for p in range(1,7):
    rp=[r for r in rows if r['pos']==p]
    print('pos%d'%p,'01-05',st(rp,1,5,5),'| 06-09',st(rp,6,9,4))
# 逐月
m=defaultdict(lambda:[0,0])
for r in rows:
    k=r['d'][:7]; m[k][1]+=1
    if 1<=r['a']<=9: m[k][0]+=1
errs=[v[1]-v[0] for v in m.values()]
print('\n0头整段: 月数%d 平均月错%.2f 最差月错%d 最好月错%d 亏月%d'%(len(m),sum(errs)/len(errs),max(errs),min(errs),sum(1 for v in m.values() if v[0]*47-v[1]*9<0)))
m5=defaultdict(lambda:[0,0])
for r in rows:
    k=r['d'][:7]; m5[k][1]+=1
    if 1<=r['a']<=5: m5[k][0]+=1
e5=[v[1]-v[0] for v in m5.values()]
print('01-05: 平均月错%.2f 最差月错%d 亏月%d'%(sum(e5)/len(e5),max(e5),sum(1 for v in m5.values() if v[0]*47-v[1]*5<0)))
# 连错 01-05
cur=0;err=[];w=0;wc=[]
for r in rows:
    if 1<=r['a']<=5:
        if cur: err.append(cur);cur=0
        w+=1
    else:
        if w: wc.append(w);w=0
        cur+=1
if cur: err.append(cur)
print('01-05 最长连错%d 平均%.2f 最长连中%d'%(max(err),sum(err)/len(err),max(wc)))
json.dump(dict(n=N),open('p32.json','w'))
