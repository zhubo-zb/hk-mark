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
    h=hk[i]['sp']
    for j in range(lo,hi):
        r=ao[j]; rows.append(dict(d=r['date'],a=r['sp'],pos=min(j-lo+1,6),gh=h//10,h=h,hp=i))
N=len(rows); cut=int(N*0.6); tr=rows[:cut]; va=rows[cut:]
def hits(rr,i): return sum(1 for r in rr if SEG[i][0]<=r['a']<=SEG[i][1])
G={}
for g in range(5):
    for p in range(1,7):
        rt=[r for r in tr if r['gh']==g and r['pos']==p]
        if len(rt)<25: G[(g,p)]=None; continue
        sc=[hits(rt,i)/len(rt) for i in range(10)]
        G[(g,p)]=sorted(range(10),key=lambda i:-sc[i])[:4]
def sel(r):
    k=(r['gh'],r['pos']); return G[k] if G.get(k) else sorted(range(10),key=lambda i:-(hits([x for x in rows if x['pos']==r['pos']],i)/len([x for x in rows if x['pos']==r['pos']])-SZ[i]/47))[:4]
def ev(rr):
    n=len(rr); hit=sum(1 for r in rr if any(SEG[i][0]<=r['a']<=SEG[i][1] for i in sel(r)))
    cost=sum(sum(SZ[i] for i in sel(r)) for r in rr)
    return dict(n=n,hr=round(100.0*hit/n,2),k=round(cost/n,2),net=hit*47-cost,per=round((hit*47-cost)/n,2),be=round(100.0*cost/n/47,2))
print('港头×位置 段级 top4 : 训练',ev(tr));print('                        验证',ev(va));print('                        全样本',ev(rows))
for g in range(5):
    line='港%d头 |'%g
    for p in range(1,7):
        line+=' p%d:%s'%(p,('+'.join(NM[i] for i in G[(g,p)]) if G.get((g,p)) else 'NA'))
    print(line)
# 对比只用位置骨架
P={1:[0,2,3,9],2:[0,1,7,9],3:[0,4,5,7],4:[1,2,3,8],5:[2,3,4,9],6:[0,4,6,7]}
def ev2(rr):
    n=len(rr); hit=sum(1 for r in rr if any(SEG[i][0]<=r['a']<=SEG[i][1] for i in P[r['pos']]))
    cost=sum(sum(SZ[i] for i in P[r['pos']]) for r in rr)
    return dict(n=n,hr=round(100.0*hit/n,2),k=round(cost/n,2),net=hit*47-cost,per=round((hit*47-cost)/n,2))
print('对照 纯位置骨架: 训练',ev2(tr),'验证',ev2(va))
# 每格样本量
cnt=Counter()
for r in rows: cnt[(r['gh'],r['pos'])]+=1
print('格样本量 min/max',min(cnt.values()),max(cnt.values()))
