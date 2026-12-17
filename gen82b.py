import json
from bisect import bisect_left
from collections import defaultdict,Counter
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
SEG=[(1,5),(6,9),(10,14),(15,19),(20,24),(25,29),(30,34),(35,39),(40,44),(45,49)]
NMS=['01-05','06-09','10-14','15-19','20-24','25-29','30-34','35-39','40-44','45-49']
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
def conc(r,n=13): return sorted(sorted(base(r),key=lambda c:-CR[r['pos']][c])[:n])
def spread(r,n=13):
    # 每段先取 CR 最高 1 码（覆盖 10 段），剩余名额按 CR 从高补
    best={}
    allc=list(range(1,50))
    for s in range(10):
        cand=[c for c in allc if si(c)==s]
        best[s]=max(cand,key=lambda c:CR[r['pos']][c])
    sel=list(best.values())
    rest=sorted([c for c in allc if c not in sel],key=lambda c:-CR[r['pos']][c])
    sel+=rest[:n-len(sel)]
    return sorted(sel[:n])
def run(label,fn):
    seq=[(r['a'] in (p:=fn(r)),len(p),r) for r in rows]
    n=len(seq);h=sum(1 for s in seq if s[0]);cost=sum(s[1] for s in seq)
    m=defaultdict(lambda:[0,0])
    for s in seq:
        k=s[2]['d'][:7];m[k][1]+=s[1]
        if s[0]: m[k][0]+=1
    nets=[v[0]*47-v[1] for v in m.values()]
    def st(ss):
        mx=0;cur=0;c6=0;cur6=0
        for s in ss:
            if not s[0]:
                cur+=1;mx=max(mx,cur)
            else:
                if cur>=6: c6+=1
                cur=0
        if cur>=6: c6+=1
        return mx,c6
    t=seq[:cut];v=seq[cut:]
    def ev(ss):
        hh=sum(1 for s in ss if s[0]);cc=sum(s[1] for s in ss);return (hh*47-cc)/len(ss)
    mx,c6=st(seq); mxt,c6t=st(t); mxv,c6v=st(v)
    # 段落覆盖：每期池里有多少个不同段
    segc=sum(len({si(c) for c in fn(r)}) for r in rows)/n
    print('%-18s 命中%.2f%% 月净%+.0f 连错%2d 连错≥6次数%2d 池段数%.2f | 训练%+.2f 验证%+.2f 验证连错%2d'%(
        label,100.0*h/n,sum(nets)/len(nets),mx,c6,segc,ev(t),ev(v),mxv))
#run('集中13(原)',conc)
run('全49分散13',spread)
for n in (15,17,19):
    run('全49分散%d'%n,lambda r,n=n:spread(r,n))
run('集中13(对照)',conc)
