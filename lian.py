import json,bisect
from collections import defaultdict, Counter
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
def hd(n): return 0 if n<10 else n//10
def nsz(h): return 9 if h==0 else 10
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
        R.append(dict(d=ao[j]['date'],p=ao[j]['period'],gh=gh,pos=min(j-lo+1,6),a=ao[j]['sp'],ah=hd(ao[j]['sp'])))
T={}
for pos in range(1,7):
    rs=[x for x in R if x['pos']==pos]
    c=[0]*5
    for x in rs: c[x['ah']]+=1
    T[pos]=(len(rs),c)
def pick(pos,m):
    n,c=T[pos]; order=sorted(range(5),key=lambda k:-c[k]); return set(order[:m])
def runs_of(S,mode='no'):
    out=[];cur=0;st=None;prev=None;seq=[]
    for x in R:
        P=S[x['pos']]
        hit=1 if x['ah'] in P else 0
        seq.append((x,hit))
    rs=[];cur=None;st=None
    for x,h in seq:
        if h==0:
            if cur is None: cur=1;st=x
            else: cur+=1
        else:
            if cur: rs.append((cur,st,prev))
            cur=None;st=None
        prev=x
    if cur: rs.append((cur,st,prev))
    return seq,rs
for m,lab,mix in [(2,'全位置2头',False),(3,'全位置3头',False)]:
    S={p:pick(p,m) for p in range(1,7)}
    seq,rs=runs_of(S)
    nh=sum(h for _,h in seq)
    rs.sort(key=lambda z:-z[0])
    print('%-12s 命中%.2f%% 均码%.1f 最长连错 %d 期 (%s→%s) 平均%.2f 分布%s'%(
        lab,100.0*nh/len(seq),sum(sum(nsz(h) for h in S[x['pos']]) for x,_ in seq)/len(seq),
        rs[0][0],rs[0][1]['d'],rs[0][2]['d'],sum(c for c,_,_ in rs)/len(rs),sorted(Counter(c for c,_,_ in rs).items())))
# 混合：pos4 3头，其余2头
S={p:pick(p,3 if p==4 else 2) for p in range(1,7)}
seq,rs=runs_of(S); nh=sum(h for _,h in seq); rs.sort(key=lambda z:-z[0])
print('%-12s 命中%.2f%% 均码%.1f 最长连错 %d 期 (%s→%s) 平均%.2f'%('pos4用3头',100.0*nh/len(seq),
    sum(sum(nsz(h) for h in S[x['pos']]) for x,_ in seq)/len(seq),rs[0][0],rs[0][1]['d'],rs[0][2]['d'],sum(c for c,_,_ in rs)/len(rs)))
