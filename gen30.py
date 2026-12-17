import json,bisect,itertools
from collections import defaultdict
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
def hd(n): return 0 if n<10 else n//10
aod=[a['date'] for a in ao]
W=[]
for i in range(len(hk)-1):
    lo=bisect.bisect_left(aod,hk[i]['date']); hi=bisect.bisect_left(aod,hk[i+1]['date'])
    if hi>lo: W.append((i,lo,hi))
i=len(hk)-1; lo=bisect.bisect_left(aod,hk[i]['date']); hi=len(ao)
if hi>lo: W.append((i,lo,hi))
R=[]
for i,lo,hi in W:
    gh=hd(hk[i]['sp'])
    for j in range(lo,hi):
        R.append(dict(d=ao[j]['date'],p=ao[j]['period'],gh=gh,pos=min(j-lo+1,6),a=ao[j]['sp']))
for x in R: x['tr']=int(x['d'][:4])<=2023
# 10 个半段（与头嵌套）
H=[]
H.append((1,5)); H.append((6,9))
for h in range(1,5):
    H.append((h*10,h*10+4)); H.append((h*10+5,h*10+9))
HS=[set(range(a,b+1)) for a,b in H]
HNAME=['01-05','06-09','10-14','15-19','20-24','25-29','30-34','35-39','40-44','45-49']
SZ=[len(s) for s in HS]
for x in R:
    x['hi']=[i for i,s in enumerate(HS) if x['a'] in s][0]
def month(out):
    dd=defaultdict(lambda:[0,0,0.0])
    for o in out:
        v=dd[o['mo']]; v[0]+=o['hit']; v[1]+=0 if o['hit'] else 1; v[2]+=47*o['hit']-o['k']
    vs=list(dd.values()); n=len(vs)
    return sum(v[1] for v in vs)/n, sum(v[0] for v in vs)/n, sum(v[2] for v in vs)/n, sum(1 for v in vs if v[2]<0), n
def ev(plan,tag):
    out=[]
    for x in R:
        hs,k=plan(x)
        out.append(dict(mo=x['d'][:7],hit=1 if x['hi'] in hs else 0,k=k,tr=x['tr'],d=x['d'],p=x['p'],
                        gh=x['gh'],pos=x['pos'],a=x['a'],hi=x['hi'],S=sorted(hs)))
    n=len(out); hit=sum(o['hit'] for o in out); ct=sum(o['k'] for o in out); net=47*hit-ct
    tr=[o for o in out if o['tr']]; te=[o for o in out if not o['tr']]
    trnet=47*sum(o['hit'] for o in tr)-sum(o['k'] for o in tr)
    tenet=47*sum(o['hit'] for o in te)-sum(o['k'] for o in te)
    merr,mhit,mnet,bad,nm=month(out)
    r=dict(tag=tag,n=n,hit=hit,ct=ct,net=net,hr=100.0*hit/n,k=ct/n,
           tr_ev=trnet/len(tr),te_ev=tenet/len(te),merr=merr,mhit=mhit,mnet=mnet,bad=bad,nm=nm)
    print('%-26s 命中%6.2f%% 均码%5.2f 净%+6d 训练%+.2f 验证%+.2f | 月错%5.2f 月净%+5.1f 亏月%2d/%d' % (
        tag,r['hr'],r['k'],net,r['tr_ev'],r['te_ev'],merr,mnet,bad,nm))
    return r,out
# 每位置选 k 个半段（训练段按EV最优）
def best_sets(pos,k,train=True):
    cnt=[0]*10; n=0
    for x in R:
        if x['pos']==pos and (x['tr'] if train else True):
            cnt[x['hi']]+=1; n+=1
    best=None
    for comb in itertools.combinations(range(10),k):
        kk=sum(SZ[i] for i in comb)
        hit=sum(cnt[i] for i in comb)
        score=(47*hit-kk*n)/n
        if best is None or score>best[0]: best=(score,comb,hit,kk,n,100.0*hit/n)
    return best
def plan_k(k,train=True):
    P={}
    info=[]
    for pos in range(1,7):
        b=best_sets(pos,k,train)
        P[pos]=set(b[1]); info.append((pos,b))
    return (lambda x:(P[x['pos']],sum(SZ[i] for i in P[x['pos']]))),P,info
print('=== 每位置最优 N 个半段（训练段选，验证段独立评估）')
for k in (2,3,4,5):
    f,P,info=plan_k(k,True)
    ev(f,'每位置%d半段'%k)
    for pos,b in info:
        print('   pos%d %s 码%d 训练命中%.1f%% EV%+.2f'%(pos,'+'.join(HNAME[i] for i in b[1]),b[3],b[5],b[0]))
print('=== 同码数对照：每位置 2 整头')
def plan_head():
    P={}
    for pos in range(1,7):
        c=[0]*5; n=0
        for x in R:
            if x['pos']==pos and x['tr']: c[hd(x['a'])]+=1; n+=1
        order=sorted(range(5),key=lambda k:-c[k])[:2]
        S=set()
        for h in order:
            for i,s in enumerate(HS):
                if any(hd(v)==h for v in s): S.add(i)
        P[pos]=S
    return (lambda x:(P[x['pos']],sum(SZ[i] for i in P[x['pos']]))),P
fh,Ph=plan_head(); ev(fh,'每位置2整头')
print('=== 4 半段 · 全样本选参')
f2,P2,info2=plan_k(4,False); ev(f2,'每位置4半段(全样本)')
for pos,b in info2:
    print('   pos%d %s 码%d 命中%.1f%% EV%+.2f'%(pos,'+'.join(HNAME[i] for i in b[1]),b[3],b[5],b[0]))
json.dump(dict(hn=HNAME,sz=SZ),open('p26_meta.json','w'),ensure_ascii=False)
