import json
from bisect import bisect_left
from collections import defaultdict
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    for j in range(lo,hi): rows.append(dict(d=ao[j]['date'],a=ao[j]['sp'],pos=min(j-lo+1,6)))
N=len(rows); cut=int(N*.6); tr=rows[:cut]; va=rows[cut:]
SEG=[(1,7),(8,14),(15,21),(22,28),(29,35),(36,42),(43,49)]
SZ=7
CR={p:{c:sum(1 for r in tr if r['pos']==p and r['a']==c)/max(sum(1 for r in tr if r['pos']==p),1) for c in range(1,50)} for p in range(1,7)}
def cd(sel): return sorted(sum([list(range(SEG[i][0],SEG[i][1]+1)) for i in sel],[]))
P={}
for p in range(1,7):
    rr=[r for r in tr if r['pos']==p];n=len(rr)
    sc={i:sum(1 for r in rr if SEG[i][0]<=r['a']<=SEG[i][1])/n - SZ/47 for i in range(7)}
    P[p]=sorted(sc,key=lambda i:-sc[i])
for KS in (2,3,4):
    for T in (0,13,16,19):
        seq=[]
        for r in rows:
            pool=cd(P[r['pos']][:KS])
            if T and len(pool)>T: pool=sorted(sorted(pool,key=lambda c:-CR[r['pos']][c])[:T])
            seq.append((r['a'] in pool,len(pool),r))
        n=len(seq);h=sum(1 for s in seq if s[0]);cost=sum(s[1] for s in seq)
        m=defaultdict(lambda:[0,0,0])
        for s in seq:
            k=s[2]['d'][:7];m[k][1]+=1;m[k][2]+=s[1]
            if s[0]: m[k][0]+=1
        nets=[v[0]*47-v[2] for v in m.values()]
        t=seq[:cut];v=seq[cut:]
        def ev(ss):
            hh=sum(1 for s in ss if s[0]);cc=sum(s[1] for s in ss);return (hh*47-cc)/len(ss)
        mx=0;cur=0
        for s in seq:
            if not s[0]: cur+=1;mx=max(mx,cur)
            else: cur=0
        print('选%d段(7码档) 剪到%-3s 码%.1f 命中%.2f%% 月净%+.0f 月错%.1f 连错%2d | 训练%+.2f 验证%+.2f'%(
            KS,(T if T else '不剪'),cost/n,100.0*h/n,sum(nets)/len(nets),
            sum(v[1]-v[0] for v in m.values())/len(m),mx,ev(t),ev(v)))
