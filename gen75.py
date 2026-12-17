import json
from bisect import bisect_left
from collections import defaultdict,Counter
import datetime
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
SEG=[(1,5),(6,9),(10,14),(15,19),(20,24),(25,29),(30,34),(35,39),(40,44),(45,49)]
def si(c):
    for i,(s,e) in enumerate(SEG):
        if s<=c<=e: return i
    return 9
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]
    for j in range(lo,hi):
        r=ao[j]
        rows.append(dict(d=r['date'],p=r['period'],a=r['sp'],sg=si(r['sp']),nums=r['nums'],
            pos=min(j-lo+1,6),hs=h['sp'],hnums=h['nums']))
for k,r in enumerate(rows):
    r['pa']=rows[k-1]['a'] if k>=1 else None
    L=0
    for j in range(k-1,-1,-1):
        if rows[j]['sg']==rows[k-1]['sg']: L+=1
        else: break
    r['run']=L
N=len(rows);cut=int(N*.6);tr=rows[:cut]
PJ={1:[0,2,3,9],2:[0,1,7,9],3:[0,4,5,7],4:[1,2,3,8],5:[2,3,4,9],6:[0,4,6,7]}
R={0:[12.4,7.6,9.3,12.8,11.7,7.2,8.6,11.4,9.0,10.0],1:[11.8,10.0,10.0,10.7,10.9,9.7,10.9,10.4,6.2,9.5],
   2:[10.2,9.1,9.9,8.8,10.6,9.1,10.9,12.0,6.9,12.4],3:[9.5,11.4,10.0,7.3,6.8,9.5,9.1,11.8,11.8,12.7],
   4:[13.3,11.4,9.2,8.1,7.4,8.1,9.6,10.7,10.3,11.8]}
POSPOOL={1:[1,9,7,6],2:[0,1,7,9],3:[0,4,1,5],4:[3,2,0,6],5:[2,8,9,3],6:[7,4,0,6]}
CELLN=Counter((r['hs']//10,r['pos']) for r in tr)
CR={p:{c:sum(1 for r in tr if r['pos']==p and r['a']==c)/max(sum(1 for r in tr if r['pos']==p),1) for c in range(1,50)} for p in range(1,7)}
def cd(sel): return sorted(sum([list(range(SEG[i][0],SEG[i][1]+1)) for i in sel],[]))
def base(r):
    gh,gw=r['hs']//10,r['hs']%10
    if r['pos']<=3 and gh>=3 and gw<=4: return set(range(1,10))|set(range(40,50))
    if r['pos']>=5: return set(cd(POSPOOL[r['pos']]))
    if CELLN[(gh,r['pos'])]>=20:
        b=list(PJ[r['pos']]); low=min(b,key=lambda i:R[gh][i]); t=max(range(10),key=lambda i:R[gh][i])
        return set(cd(b if t in b else [t if i==low else i for i in b]))
    return set(cd(POSPOOL[r['pos']]))
def p13(r): return sorted(sorted(base(r),key=lambda c:-CR[r['pos']][c])[:13])
# 信号定义 + 训练段每格 top 段
SIG={}
SIG['hk_sp']=lambda r:r['hs']
SIG['期号和mod10']=lambda r:sum(int(c) for c in str(r['p']))%10
SIG['hk和段']=lambda r:(sum(r['hnums'])//5)%10
SIG['hk最小段']=lambda r:si(min(r['hnums']))
SIG['连续同段']=lambda r:min(r['run'],4)
SIG['hk头']=lambda r:r['hs']//10
TOPS={}
for n,f in SIG.items():
    tab=defaultdict(Counter)
    for r in tr: tab[f(r)][r['sg']]+=1
    TOPS[n]={v:[s for s,_ in c.most_common()] if c.total()>=30 else [] for v,c in tab.items()}
def inject(r,n,K,mode):
    pool=set(p13(r)); order=TOPS[n].get(SIG[n](r),[])
    for s in order[:K]:
        seg=set(range(SEG[s][0],SEG[s][1]+1))
        if seg&pool: continue
        if mode=='swap':
            losers=sorted(pool,key=lambda c:CR[r['pos']][c])[:len(seg)]
            pool=(pool-set(losers))|seg
        else: pool|=seg
    return sorted(pool)
def run(label,fn):
    seq=[]
    for r in rows:
        p=fn(r); seq.append((r['a'] in p,len(p),r))
    n=len(seq);h=sum(1 for s in seq if s[0]);cost=sum(s[1] for s in seq)
    m=defaultdict(lambda:[0,0,0])
    for s in seq:
        k=s[2]['d'][:7];m[k][2]+=s[1]
        if s[0]: m[k][0]+=1
    nets=[v[0]*47-v[2] for v in m.values()]
    def streak(ss):
        mx=0;cur=0
        for s in ss:
            if not s[0]: cur+=1;mx=max(mx,cur)
            else: cur=0
        return mx
    t=seq[:cut];v=seq[cut:]
    def ev(ss):
        hh=sum(1 for s in ss if s[0]);cc=sum(s[1] for s in ss);return (hh*47-cc)/len(ss)
    print('%-28s 码%.2f 命中%.2f%% 月净%+.0f 连错%2d | 训练%+.2f 验证%+.2f 后段连错%2d'%(
        label,cost/n,100.0*h/n,sum(nets)/len(nets),streak(seq),ev(t),ev(v),streak(v)))
run('13码(原)',p13)
for n in SIG:
    for K in (1,2):
        run('%s top%d swap'%(n,K),lambda r,n=n,K=K:inject(r,n,K,'swap'))
