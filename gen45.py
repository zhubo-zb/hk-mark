import json
from bisect import bisect_left
from collections import Counter,defaultdict
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]; rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]['sp']
    for j in range(lo,hi):
        r=ao[j]; rows.append(dict(d=r['date'],gw=h%10,gh=h//10,ah=r['sp']//10,pos=min(j-lo+1,6)))
N=len(rows); cut=int(N*.6); tr=rows[:cut]; va=rows[cut:]
def ev(rr,pk):
    n=len(rr); hit=0;cost=0
    for r in rr:
        hs=pk(r); cost+=sum(9 if h==0 else 10 for h in hs); hit+= 1 if r['ah'] in hs else 0
    return dict(n=n,hr=round(100.0*hit/n,2),k=round(cost/n,2),net=hit*47-cost,per=round((hit*47-cost)/n,2),be=round(100.0*cost/n/47,2))
W1={}
for w in range(10):
    c=Counter(r['ah'] for r in tr if r['gw']==w); W1[w]=[max(range(5),key=lambda h:c.get(h,0))]
def pk(r): return W1[r['gw']]
print('港尾→单头(10码) 训练',ev(tr,pk));print('                验证',ev(va,pk));print('                全样本',ev(rows,pk))
for w in range(10): print('  %d尾 买 %d头'%(w,W1[w][0]))
# 用两段稳定的 9/7/1 尾 单独，其余用 港头×位置 底座(段级) 太复杂，先算 3 格单独
print()
S=[r for r in rows if r['gw'] in (9,7,1)]
for w in (9,7,1):
    s=[r for r in rows if r['gw']==w]; hh={9:1,7:2,1:4}[w]
    print('  %d尾→%d头 全样本 n=%d 该头占比%.1f%% 保本21.3%% 净%+d'%(w,hh,len(s),100.0*sum(1 for r in s if r['ah']==hh)/len(s),sum(1 for r in s if r['ah']==hh)*47-len(s)*10))
# 只在 1/7/9 尾出手，其余不出手
n2=len(S); hit2=sum(1 for r in S if r['ah']=={9:1,7:2,1:4}[r['gw']])
print('  1/7/9尾合计(每期也照此) n=%d 中%d %.1f%% 净%+d'%(n2,hit2,100.0*hit2/n2,hit2*47-len(S)*10))
# 连错/月错 单头版
def rstat(pk):
    cur=0;err=[];w=0;wc=[]
    for r in rows:
        if r['ah'] in pk(r):
            if cur: err.append(cur);cur=0
            w+=1
        else:
            if w: wc.append(w);w=0
            cur+=1
    m=defaultdict(lambda:[0,0])
    for r in rows: m[r['d'][:7]][1]+=1
    for r in rows:
        if r['ah'] in pk(r): m[r['d'][:7]][0]+=1
    errs=[v[1]-v[0] for v in m.values()]
    return max(err),round(sum(err)/len(err),2),max(wc),round(sum(errs)/len(errs),2)
print('单头版 连错/月错',rstat(pk))
