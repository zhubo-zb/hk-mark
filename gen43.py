import json
from bisect import bisect_left
from collections import defaultdict,Counter
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]['sp']
    for j in range(lo,hi):
        r=ao[j]; rows.append(dict(d=r['date'],h=h,gh=h//10,gw=h%10,a=r['sp'],ah=r['sp']//10,pos=min(j-lo+1,6)))
N=len(rows); cut=int(N*0.6); tr=rows[:cut]; va=rows[cut:]
def chi2(tab,keys,ks):
    chi=0;df=0
    for k in keys:
        c=tab[k]; n=sum(c.values()); e=n/float(len(ks))
        if n<15: continue
        df+=len(ks)-1
        chi+=sum((c.get(x,0)-e)**2/e for x in ks)
    return chi,df
# 1) 港尾 -> 澳头
T1=defaultdict(Counter)
for r in rows: T1[r['gw']][r['ah']]+=1
print('港尾 -> 澳头(%)  样本')
for w in range(10):
    c=T1[w]; n=sum(c.values())
    print(' %d尾 n=%3d '%(w,n)+'  '.join('%d头%.1f'%(h,100.0*c.get(h,0)/n) for h in range(5))+'   最热 %d头'%max(range(5),key=lambda h:c.get(h,0)))
print('   卡方',[round(x,1) for x in chi2(T1,range(10),range(5))])
# 2) 港头×港尾 -> 澳头 联合
T2=defaultdict(Counter)
for r in rows: T2[(r['gh'],r['gw'])][r['ah']]+=1
ch,df=chi2(T2,[(g,w) for g in range(5) for w in range(10)],range(5))
print('港头×港尾 -> 澳头 卡方 %.1f df %d  (5%%临界约%d)'%(ch,df,df+2.2*(2*df)**.5))
# 3) 逐格（训练段选 top2）
G={}
for g in range(5):
    for w in range(10):
        rt=[r for r in tr if r['gh']==g and r['gw']==w]
        if len(rt)<20: G[(g,w)]=None; continue
        c=Counter(r['ah'] for r in rt); n=sum(c.values())
        G[(g,w)]=[h for h in sorted(range(5),key=lambda h:-c.get(h,0))[:2]]
def ev(rr,pk):
    n=len(rr); hit=0;cost=0
    for r in rr:
        hs=pk(r); cost+=sum(9 if h==0 else 10 for h in hs)
        hit+= 1 if r['ah'] in hs else 0
    return dict(n=n,hr=round(100.0*hit/n,2),k=round(cost/n,2),net=hit*47-cost,per=round((hit*47-cost)/n,2),be=round(100.0*cost/n/47,2))
def pk(r):
    v=G.get((r['gh'],r['gw']))
    if v: return v
    c=Counter(x['ah'] for x in tr if x['gh']==r['gh']); return [h for h in sorted(range(5),key=lambda h:-c.get(h,0))[:2]]
print('逐格top2 训练',ev(tr,pk));print('          验证',ev(va,pk));print('          全样本',ev(rows,pk))
# 4) 只按港尾 top2
W={}
for w in range(10):
    c=Counter(r['ah'] for r in tr if r['gw']==w)
    W[w]=sorted(range(5),key=lambda h:-c.get(h,0))[:2]
def pk2(r): return W[r['gw']]
print('港尾top2 训练',ev(tr,pk2));print('        验证',ev(va,pk2));print('        全样本',ev(rows,pk2))
for w in range(10): print('   %d尾 -> 买 %s'%(w,'+'.join('%d头'%h for h in W[w])))
# 5) 每格明细
print('\n港头×港尾 逐格（训练段选 top2 / 样本 / 全样本该格top2命中率）')
for g in range(5):
    for w in range(10):
        c=T2[(g,w)]; n=sum(c.values())
        v=G.get((g,w))
        top=','.join('%d头%.0f%%'%(h,100.0*c.get(h,0)/n) for h in sorted(range(5),key=lambda h:-c.get(h,0))[:2])
        print('  港%d头%d尾 n=%3d  买 %-8s (%s)'%(g,w,n,('+'.join('%d'%h for h in v)+'头') if v else '样本不足',top))
json.dump(dict(G={('%d,%d'%k):v for k,v in G.items()},W={str(k):v for k,v in W.items()},T2={('%d,%d'%k):dict(v) for k,v in T2.items()}),
          open('p36.json','w'),ensure_ascii=False,default=int)
