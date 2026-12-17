import json
from bisect import bisect_left
from collections import Counter,defaultdict
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
def hd(x):
    if x<=0: return 0
    while x>49: x//=10
    return x//10
def csize(hs): return sum(9 if x==0 else 10 for x in hs)
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]['sp']
    for j in range(lo,hi):
        r=ao[j]; rows.append(dict(d=r['date'],h=h,a=r['sp'],ah=r['sp']//10,pos=min(j-lo+1,6)))
N=len(rows)
def stat(rr,pick):
    hit=0;cost=0
    for r in rr:
        hs=pick(r); cost+=csize(hs)
        if r['ah'] in hs: hit+=1
    n=len(rr); return dict(n=n,hit=hit,hr=round(100.0*hit/n,2),k=round(cost/n,2),
        net=hit*47-cost,per=round((hit*47-cost)/n,2),be=round(100.0*cost/n/47,2),base=round(100.0*cost/n/49,2))
# 1) 修正四指令净额
for nm,f in [('四指令并集',lambda r:{hd(2*r['h']),0,1,hd(r['h']*r['h'])}),
             ('只差(买0头)',lambda r:{0}),('只商(买1头)',lambda r:{1}),
             ('只和',lambda r:{hd(2*r['h'])}),('只积',lambda r:{hd(r['h']*r['h'])})]:
    print(nm,stat(rows,f))
# 2) 49 港特 -> 澳头 卡方
tot=defaultdict(Counter)
for r in rows: tot[r['h']][r['ah']]+=1
chi=0;dfree=0
for h,c in tot.items():
    n=sum(c.values()); e=n/5.0
    if n>=20:
        dfree+=4
        chi+=sum((c.get(k,0)-e)**2/e for k in range(5))
print('49×5 卡方 chi=%.1f df=%d  (5%%临界约%.0f, 1%%约%.0f)'%(chi,dfree,dfree+2.2*(2*dfree)**.5,dfree+3.0*(2*dfree)**.5))
# 3) 训练段 per-h 选 top2 / top3 头
cut=int(N*0.6); tr=rows[:cut]; va=rows[cut:]
tab2={};tab3={}
for h,c in tot.items():
    ctr=Counter(r['ah'] for r in tr if r['h']==h)
    n=sum(ctr.values())
    s=sorted(range(5),key=lambda k:-(ctr.get(k,0)/max(n,1)))
    tab2[h]=set(s[:2]); tab3[h]=set(s[:3])
print('样本少的h:',sum(1 for h in tab2 if sum(1 for r in tr if r['h']==h)<20))
print('per-h top2 训练',stat(tr,lambda r:tab2[r['h']]),'验证',stat(va,lambda r:tab2[r['h']]))
print('per-h top3 全样本',stat(rows,lambda r:tab3[r['h']]),'验证',stat(va,lambda r:tab3[r['h']]))
# 4) 全样本选 per-h top2（乐观上界，看最多能到多少）
tab2f={}
for h,c in tot.items():
    s=sorted(range(5),key=lambda k:-c.get(k,0)); tab2f[h]=set(s[:2])
print('全样本top2(上界)',stat(rows,lambda r:tab2f[r['h']]))
json.dump(dict(chi=chi,df=dfree,tab2={str(k):sorted(v) for k,v in tab2.items()}),
          open('p31.json','w'),ensure_ascii=False,default=int)
