import json
from bisect import bisect_left
from collections import defaultdict,Counter
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]; sp=[r['sp'] for r in ao]
SEG=[(1,5),(6,9),(10,14),(15,19),(20,24),(25,29),(30,34),(35,39),(40,44),(45,49)]
PJ={1:[0,2,3,9],2:[0,1,7,9],3:[0,4,5,7],4:[1,2,3,8],5:[2,3,4,9],6:[0,4,6,7]}
R={0:[12.4,7.6,9.3,12.8,11.7,7.2,8.6,11.4,9.0,10.0],1:[11.8,10.0,10.0,10.7,10.9,9.7,10.9,10.4,6.2,9.5],
   2:[10.2,9.1,9.9,8.8,10.6,9.1,10.9,12.0,6.9,12.4],3:[9.5,11.4,10.0,7.3,6.8,9.5,9.1,11.8,11.8,12.7],
   4:[13.3,11.4,9.2,8.1,7.4,8.1,9.6,10.7,10.3,11.8]}
POSPOOL={1:[1,9,7,6],2:[0,1,7,9],3:[0,4,1,5],4:[3,2,0,6],5:[2,8,9,3],6:[7,4,0,6]}
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]['sp']
    for j in range(lo,hi):
        rows.append(dict(d=ao[j]['date'],a=sp[j],gh=h//10,gw=h%10,pos=min(j-lo+1,6)))
N=len(rows); cut=int(N*.6); tr=rows[:cut]
CELLN=Counter((r['gh'],r['pos']) for r in tr)
CR={p:{c:sum(1 for r in tr if r['pos']==p and r['a']==c)/max(sum(1 for r in tr if r['pos']==p),1) for c in range(1,50)} for p in range(1,7)}
def segidx(c):
    for i,(s,e) in enumerate(SEG):
        if s<=c<=e: return i
    return 9
def cd(sel): return sorted(sum([list(range(SEG[i][0],SEG[i][1]+1)) for i in sel],[]))
def base(r):
    if r['pos']<=3 and r['gh']>=3 and r['gw']<=4: return set(range(1,10))|set(range(40,50))
    if r['pos']>=5: return set(cd(POSPOOL[r['pos']]))
    if CELLN[(r['gh'],r['pos'])]>=20:
        b=list(PJ[r['pos']]); low=min(b,key=lambda i:R[r['gh']][i]); t=max(range(10),key=lambda i:R[r['gh']][i])
        return set(cd(b if t in b else [t if i==low else i for i in b]))
    return set(cd(POSPOOL[r['pos']]))
def p13(r): return set(sorted(base(r),key=lambda c:-CR[r['pos']][c])[:13])
def run(label,fn):
    seq=[]
    for r in rows: seq.append((r['a'] in (p:=fn(r)),len(p),r))
    n=len(seq);h=sum(1 for s in seq if s[0]);cost=sum(s[1] for s in seq)
    m=defaultdict(lambda:[0,0,0])
    for s in seq:
        k=s[2]['d'][:7];m[k][1]+=1;m[k][2]+=s[1]
        if s[0]: m[k][0]+=1
    nets=[v[0]*47-v[2] for v in m.values()]
    mx=0;cur=0
    for s in seq:
        if not s[0]: cur+=1; mx=max(mx,cur)
        else: cur=0
    t=seq[:cut];v=seq[cut:]
    def ev(ss):
        hh=sum(1 for s in ss if s[0]);cc=sum(s[1] for s in ss);return (hh*47-cc)/len(ss)
    print('%-30s 码%.2f 命中%.2f%% 每期%+.2f 月净%+.0f 连错%2d | 训练%+.2f 验证%+.2f'%(
        label,cost/n,100.0*h/n,(h*47-cost)/n,sum(nets)/len(nets),mx,ev(t),ev(v)))
# 跟随最近 K 期开奖所在段（强制纳入，替换最弱）
def make_follow(K):
    def f(r):
        i=rows.index(r) if False else None
        return None
    return f
def run_follow(K):
    seq=[]
    for idx,r in enumerate(rows):
        pool=p13(r)
        if idx>=K:
            hot={segidx(rows[idx-j]['a']) for j in range(1,K+1)}
            for si in hot:
                cd_i=list(range(SEG[si][0],SEG[si][1]+1))
                if not (set(cd_i)&pool):
                    # 替换池内训练最弱的同数量码
                    worst=sorted(pool,key=lambda c:-CR[r['pos']][c])  # 先空
                    # 用最弱的码换进来
                    losers=sorted(pool,key=lambda c:CR[r['pos']][c])[:len(cd_i)]
                    pool=set(pool)-set(losers)|set(cd_i)
        seq.append((r['a'] in pool,len(pool),r))
    n=len(seq);h=sum(1 for s in seq if s[0]);cost=sum(s[1] for s in seq)
    m=defaultdict(lambda:[0,0,0])
    for s in seq:
        k=s[2]['d'][:7];m[k][1]+=1;m[k][2]+=s[1]
        if s[0]: m[k][0]+=1
    nets=[v[0]*47-v[2] for v in m.values()]
    mx=0;cur=0
    for s in seq:
        if not s[0]: cur+=1; mx=max(mx,cur)
        else: cur=0
    t=seq[:cut];v=seq[cut:]
    def ev(ss):
        hh=sum(1 for s in ss if s[0]);cc=sum(s[1] for s in ss);return (hh*47-cc)/len(ss)
    print('%-30s 码%.2f 命中%.2f%% 每期%+.2f 月净%+.0f 连错%2d | 训练%+.2f 验证%+.2f'%(
        '跟随最近%d期开奖段'%K,cost/n,100.0*h/n,(h*47-cost)/n,sum(nets)/len(nets),mx,ev(t),ev(v)))
run('13码(原)',p13)
for K in (1,2,3):
    run_follow(K)
