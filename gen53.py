import json
from bisect import bisect_left
from collections import defaultdict,Counter
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
SEG=[(1,5),(6,9),(10,14),(15,19),(20,24),(25,29),(30,34),(35,39),(40,44),(45,49)]
SZ=[5,4,5,5,5,5,5,5,5,5]
PJ={1:[0,2,3,9],2:[0,1,7,9],3:[0,4,5,7],4:[1,2,3,8],5:[2,3,4,9],6:[0,4,6,7]}
R={0:[12.4,7.6,9.3,12.8,11.7,7.2,8.6,11.4,9.0,10.0],1:[11.8,10.0,10.0,10.7,10.9,9.7,10.9,10.4,6.2,9.5],
   2:[10.2,9.1,9.9,8.8,10.6,9.1,10.9,12.0,6.9,12.4],3:[9.5,11.4,10.0,7.3,6.8,9.5,9.1,11.8,11.8,12.7],
   4:[13.3,11.4,9.2,8.1,7.4,8.1,9.6,10.7,10.3,11.8]}
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]['sp']
    for j in range(lo,hi):
        r=ao[j]; rows.append(dict(d=r['date'],a=r['sp'],gh=h//10,gw=h%10,pos=min(j-lo+1,6)))
N=len(rows); cut=int(N*.6); tr=rows[:cut]
CELLN=Counter((r['gh'],r['pos']) for r in tr)
def pool(rr,key):
    n=len(rr)
    if key=='abs': sc={i:sum(1 for r in rr if SEG[i][0]<=r['a']<=SEG[i][1])/n - SZ[i]/47 for i in range(10)}
    else: sc={i:(sum(1 for r in rr if SEG[i][0]<=r['a']<=SEG[i][1])/n)/(SZ[i]/47) for i in range(10)}
    return sorted(sc,key=lambda i:-sc[i])[:4]
for key in ('abs','rel'):
    pospool={p:pool([r for r in tr if r['pos']==p],key) for p in range(1,7)}
    def gridsel(r):
        b=list(PJ.get(r['pos'],6)); low=min(b,key=lambda i:R[r['gh']][i]); t=max(range(10),key=lambda i:R[r['gh']][i])
        return b if t in b else [t if i==low else i for i in b]
    def cd(sel): return sum([list(range(SEG[i][0],SEG[i][1]+1)) for i in sel],[])
    seq=[]
    for r in rows:
        if r['pos']<=3 and r['gh']>=3 and r['gw']<=4: c=set(range(1,10))|set(range(40,50))
        elif CELLN[(r['gh'],r['pos'])]>=20: c=set(cd(gridsel(r)))
        else: c=set(cd(pospool[r['pos']]))
        seq.append((r['a'] in c,len(c),r))
    n=len(seq); h=sum(1 for s in seq if s[0]); cost=sum(s[1] for s in seq)
    m=defaultdict(lambda:[0,0,0])
    for s in seq:
        k=s[2]['d'][:7]; m[k][1]+=1; m[k][2]+=s[1]
        if s[0]: m[k][0]+=1
    nets=[v[0]*47-v[2] for v in m.values()]
    print('%s 命中%.2f%% 码%.2f 净%+d 每期%+.2f | 月净均值%+.1f 最差月%+d 最好月%+d 赚月%d/%d'%(
        '绝对edge' if key=='abs' else '相对edge',
        100.0*h/n,cost/n,h*47-cost,(h*47-cost)/n,sum(nets)/len(nets),min(nets),max(nets),sum(1 for x in nets if x>0),len(nets)))
# 月账（当前线上参数=abs）
print('\n算术：命中率 vs 月净（19.6码/期，30期/月）')
for H in (0.46,0.47,0.4706,0.48,0.50,0.52,0.55,0.60,0.667):
    print('  命中%.1f%% -> 月净%+.0f 注（投入%.0f 回收%.0f）'%(100*H,30*(47*H-19.6),30*19.6,30*47*H))
print('\n要月错 10 期（命中66.7%）所需码数：')
for K in (20,30,32,35,40,49):
    print('  %d码 随机命中%.1f%%  保本%.1f%%'%(K,100.0*K/49,100.0*K/47))
