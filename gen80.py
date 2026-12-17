import json
from bisect import bisect_left
from collections import defaultdict,Counter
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
        r=ao[j]; rows.append(dict(d=r['date'],a=r['sp'],pos=min(j-lo+1,6),hs=h['sp'],sg=si(r['sp'])))
N=len(rows);cut=int(N*.6);tr=rows[:cut]
PJ={1:[0,2,3,9],2:[0,1,7,9],3:[0,4,5,7],4:[1,2,3,8],5:[2,3,4,9],6:[0,4,6,7]}
POSPOOL={1:[1,9,7,6],2:[0,1,7,9],3:[0,4,1,5],4:[3,2,0,6],5:[2,8,9,3],6:[7,4,0,6]}
CELLN=Counter((r['hs']//10,r['pos']) for r in tr)
CR={p:{c:sum(1 for r in tr if r['pos']==p and r['a']==c)/max(sum(1 for r in tr if r['pos']==p),1) for c in range(1,50)} for p in range(1,7)}
def cd(sel): return sorted(sum([list(range(SEG[i][0],SEG[i][1]+1)) for i in sel],[]))
def base_static(r):
    gh,gw=r['hs']//10,r['hs']%10
    if r['pos']<=3 and gh>=3 and gw<=4: return set(range(1,10))|set(range(40,50))
    if r['pos']>=5: return set(cd(POSPOOL[r['pos']]))
    if CELLN[(gh,r['pos'])]>=20:
        b=list(PJ[r['pos']]); low=min(b,key=lambda i:R0[gh][i]); t=max(range(10),key=lambda i:R0[gh][i])
        return set(cd(b if t in b else [t if i==low else i for i in b]))
    return set(cd(POSPOOL[r['pos']]))
R0={0:[12.4,7.6,9.3,12.8,11.7,7.2,8.6,11.4,9.0,10.0],1:[11.8,10.0,10.0,10.7,10.9,9.7,10.9,10.4,6.2,9.5],
   2:[10.2,9.1,9.9,8.8,10.6,9.1,10.9,12.0,6.9,12.4],3:[9.5,11.4,10.0,7.3,6.8,9.5,9.1,11.8,11.8,12.7],
   4:[13.3,11.4,9.2,8.1,7.4,8.1,9.6,10.7,10.3,11.8]}
def p13(r,bfn): return sorted(sorted(bfn(r),key=lambda c:-CR[r['pos']][c])[:13])
def run(label,bfn):
    seq=[(r['a'] in (p:=p13(r,bfn)),len(p),r) for r in rows]
    n=len(seq);h=sum(1 for s in seq if s[0]);cost=sum(s[1] for s in seq)
    m=defaultdict(lambda:[0,0])
    for s in seq:
        k=s[2]['d'][:7];m[k][1]+=s[1]
        if s[0]: m[k][0]+=1
    nets=[v[0]*47-v[1] for v in m.values()]
    mx=0;cur=0
    for s in seq:
        if not s[0]: cur+=1;mx=max(mx,cur)
        else: cur=0
    t=seq[:cut];v=seq[cut:]
    def ev(ss):
        hh=sum(1 for s in ss if s[0]);cc=sum(s[1] for s in ss);return (hh*47-cc)/len(ss)
    print('%-24s 命中%.2f%% 月净%+.0f 连错%2d | 训练%+.2f 验证%+.2f'%(
        label,100.0*h/n,sum(nets)/len(nets),mx,ev(t),ev(v)))
# 滚动 R（港头×段 命中率，用最近 W 期）
def make_roll(W):
    cache={}
    def bfn(r):
        i=rows.index(r)
        if i<W+10: return base_static(r)
        lo=i-W
        if lo in cache: pass
        c=defaultdict(lambda:[0]*10)
        for k in range(lo,i):
            c[rows[k]['hs']//10][rows[k]['sg']]+=1
        Rr={}
        for g in range(5):
            tot=sum(c[g]) or 1
            Rr[g]=[100.0*x/tot for x in c[g]]
        gh,gw=r['hs']//10,r['hs']%10
        if r['pos']<=3 and gh>=3 and gw<=4: return set(range(1,10))|set(range(40,50))
        if r['pos']>=5: return set(cd(POSPOOL[r['pos']]))
        b=list(PJ[r['pos']]); low=min(b,key=lambda i:Rr[gh][i]); t=max(range(10),key=lambda i:Rr[gh][i])
        return set(cd(b if t in b else [t if i==low else i for i in b]))
    return bfn
run('静态R(原)',base_static)
for W in (150,300,600,1200):
    run('滚动R %d期'%W,make_roll(W))
