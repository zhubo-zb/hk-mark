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
        rows.append(dict(d=ao[j]['date'],a=ao[j]['sp'],gh=h//10,gw=h%10,pos=min(j-lo+1,6)))
N=len(rows); cut=int(N*.6); tr=rows[:cut]; va=rows[cut:]
print('每格：训练段里各头（0-4）频率，比较「买1头最热」vs「买2头最热」净额')
plan={}; stat={}
for g in range(5):
    for p in range(1,7):
        rr=[r for r in tr if r['gh']==g and r['pos']==p]
        n=len(rr)
        if n==0: continue
        fr=[sum(1 for r in rr if r['a']//10==hh)/n for hh in range(5)]
        o1=sorted(range(5),key=lambda x:-fr[x])
        e1=47*fr[o1[0]]-10; e2=47*(fr[o1[0]]+fr[o1[1]])-20
        plan[(g,p)]=('1头' if e1>e2 else '2头',o1[:1] if e1>e2 else o1[:2],n,e1,e2)
        stat[(g,p)]=(fr,o1,n)
# 回测
def run(rule):
    seq=[]
    for r in rows:
        k=(r['gh'],r['pos'])
        if k not in plan: c=set(); 
        else:
            nm,hs,n,e1,e2=plan[k]
            if rule=='dyn': hs=hs
            elif rule=='all1': hs=stat[k][1][:1]
            elif rule=='all2': hs=stat[k][1][:2]
            elif rule=='pre': hs=n and ((hs) if e2>=0 else stat[k][1][:2])
            c=set(hh*10+1 for hh in hs)|set(hh*10+d for hh in hs for d in range(2,10))
        seq.append((r['a'] in c,len(c),r))
    n=len(seq);h=sum(1 for s in seq if s[0]);cost=sum(s[1] for s in seq)
    m=defaultdict(lambda:[0,0,0])
    for s in seq:
        k=s[2]['d'][:7]; m[k][1]+=1; m[k][2]+=s[1]
        if s[0]: m[k][0]+=1
    nets=[v[0]*47-v[2] for v in m.values()]
    t=seq[:cut];v=seq[cut:]
    def ev(ss):
        hh=sum(1 for s in ss if s[0]);cc=sum(s[1] for s in ss);return (hh*47-cc)/len(ss)
    print('%-4s 码%.2f 命中%.1f%% 月净%+.0f 净%+d 赚月%d/%d 月错%.1f | 训练%+.2f 验证%+.2f'%(
        rule,cost/n,100.0*h/n,sum(nets)/len(nets),h*47-cost,sum(1 for x in nets if x>0),len(nets),
        sum(v[1]-v[0] for v in m.values())/len(m),ev(t),ev(v)))
for r in ('dyn','all1','all2'): run(r)
print('\n各格选择（g=港头, pos=窗口位置）：')
for g in range(5):
    line=[]
    for p in range(1,7):
        k=(g,p)
        if k in plan:
            nm,hs,n,e1,e2=plan[k]
            line.append('p%d:%s(n%d,E1%+.1f/E2%+.1f)'%(p,nm,n,e1,e2))
    print(' 港%d头  '%g+' | '.join(line))
print('\n整体：单头格数=%d，双头格数=%d'%(sum(1 for v in plan.values() if v[0]=='1头'),sum(1 for v in plan.values() if v[0]=='2头')))
