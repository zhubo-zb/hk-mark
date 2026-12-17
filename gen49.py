import json
from bisect import bisect_left
from collections import defaultdict,Counter
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
SEG=[(1,5),(6,9),(10,14),(15,19),(20,24),(25,29),(30,34),(35,39),(40,44),(45,49)]
SZ=[5,4,5,5,5,5,5,5,5,5]
NM=['01-05','06-09','10-14','15-19','20-24','25-29','30-34','35-39','40-44','45-49']
PJ={1:[0,2,3,9],2:[0,1,7,9],3:[0,4,5,7],4:[1,2,3,8],5:[2,3,4,9],6:[0,4,6,7]}
R={0:[12.4,7.6,9.3,12.8,11.7,7.2,8.6,11.4,9.0,10.0],1:[11.8,10.0,10.0,10.7,10.9,9.7,10.9,10.4,6.2,9.5],
   2:[10.2,9.1,9.9,8.8,10.6,9.1,10.9,12.0,6.9,12.4],3:[9.5,11.4,10.0,7.3,6.8,9.5,9.1,11.8,11.8,12.7],
   4:[13.3,11.4,9.2,8.1,7.4,8.1,9.6,10.7,10.3,11.8]}
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]['sp']
    for j in range(lo,hi):
        r=ao[j]; rows.append(dict(d=r['date'],p=r['period'],a=r['sp'],h=h,gh=h//10,gw=h%10,pos=min(j-lo+1,6)))
def base_sel(pos,g):
    b=list(PJ.get(pos,6)); low=min(b,key=lambda i:R[g][i]); t=max(range(10),key=lambda i:R[g][i])
    return b if t in b else [t if i==low else i for i in b]
def cs(r):
    if r['gh']>=3 and r['gw']<=4: return set(range(1,10))|set(range(40,50)),'特例'
    s=set()
    for i in base_sel(r['pos'],r['gh']): s|=set(range(SEG[i][0],SEG[i][1]+1))
    return s,'底座'
for r in rows: r['cd'],r['mode']=cs(r); r['hit']=r['a'] in r['cd']
# 最长连错段
best=None;cur=[]
for r in rows:
    if not r['hit']: cur.append(r)
    else:
        if best is None or len(cur)>len(best): best=list(cur)
        cur=[]
if cur and (best is None or len(cur)>len(best)): best=list(cur)
print('最长连错 %d 期  %s → %s'%(len(best),best[0]['d'],best[-1]['d']))
for r in best:
    print('  %s 第%d期 pos%d 港%d头%d尾 %s 买%d码 开%02d'%(r['d'],r['p'],r['pos'],r['gh'],r['gw'],r['mode'],len(r['cd']),r['a']))
# 各格命中率
G=defaultdict(lambda:[0,0])
for r in rows:
    G[(r['gh'],r['pos'])][1]+=1
    if r['hit']: G[(r['gh'],r['pos'])][0]+=1
print('\n格命中率（港头,位置）')
for k in sorted(G,key=lambda k:G[k][0]/G[k][1]):
    print('  港%d头 pos%d n=%d %.1f%%'%(k[0],k[1],G[k][1],100.0*G[k][0]/G[k][1]))
json.dump([{kk:r[kk] for kk in ('d','p','pos','gh','gw','a','hit')} for r in rows],open('p37.json','w'),ensure_ascii=False,default=int)
