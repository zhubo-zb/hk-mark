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
        r=ao[j]; rows.append(dict(d=r['date'],a=r['sp'],h=h,gh=h//10,gw=h%10,pos=min(j-lo+1,6)))
N=len(rows); cut=int(N*.6); tr=rows[:cut]
CELLN=Counter((r['gh'],r['pos']) for r in tr)
def mkpool(rr):
    n=len(rr); sc={i:sum(1 for r in rr if SEG[i][0]<=r['a']<=SEG[i][1])/n - SZ[i]/47 for i in range(10)}
    return sorted(sc,key=lambda i:-sc[i])[:4]
pospool={p:mkpool([r for r in tr if r['pos']==p]) for p in range(1,7)}
tailpool=mkpool([r for r in tr if r['pos']>=4])
def gridsel(r):
    b=list(PJ.get(r['pos'],6)); low=min(b,key=lambda i:R[r['gh']][i]); t=max(range(10),key=lambda i:R[r['gh']][i])
    return b if t in b else [t if i==low else i for i in b]
def codes(sel): return sum([list(range(SEG[i][0],SEG[i][1]+1)) for i in sel],[])
def sim(mode,thr=60):
    seq=[];cost=0
    for r in rows:
        if r['gh']>=3 and r['gw']<=4:
            cd=set(range(1,10))|set(range(40,50))
        elif mode=='tail' and r['pos']>=4:
            cd=set(codes(tailpool))
        elif mode=='cell' and CELLN[(r['gh'],r['pos'])]>=thr:
            cd=set(codes(gridsel(r)))
        else:
            cd=set(codes(pospool[r['pos']]))
        hit=r['a'] in cd; cost+=len(cd); seq.append((hit,len(cd),r))
    return seq,cost
def report(seq,cost, tag):
    n=len(seq); h=sum(1 for s in seq if s[0]); mx=0;cur=0;st=0;bp=(0,0)
    for i,s in enumerate(seq):
        if not s[0]:
            if cur==0: st=i
            cur+=1
            if cur>mx: mx=cur;bp=(st,i)
        else: cur=0
    m=defaultdict(lambda:[0,0])
    for s in seq: m[s[2]['d'][:7]][1]+=1
    for s in seq:
        if s[0]: m[s[2]['d'][:7]][0]+=1
    errs=[v[1]-v[0] for v in m.values()]
    tr_=seq[:cut]; va=seq[cut:]
    ht=sum(1 for s in tr_ if s[0]); hv=sum(1 for s in va if s[0]); ct=sum(s[1] for s in tr_); cv=sum(s[1] for s in va)
    print('%-34s 全%.2f%% 码%.2f 净%+d 月错%.2f 最长连错%2d(%s→%s) 训练%+.2f 验证%+.2f'%(
        tag,100.0*h/n,1.0*cost/n,h*47-cost,sum(errs)/len(errs),mx,seq[bp[0]][2]['d'],seq[bp[1]][2]['d'],
        (ht*47-ct)/len(tr_),(hv*47-cv)/len(va)))
for thr in (20,30,40,60,100,10**9):
    seq,c=sim('cell',thr); report(seq,c,'格n>=%s'%(thr if thr<10**8 else '无限'))
seq,c=sim('tail'); report(seq,c,'pos4-6合并池')
# 合并池 + 只信 n>=60 格
def sim2(thr):
    seq=[];cost=0
    for r in rows:
        if r['gh']>=3 and r['gw']<=4: cd=set(range(1,10))|set(range(40,50))
        elif r['pos']>=4: cd=set(codes(tailpool))
        elif CELLN[(r['gh'],r['pos'])]>=thr: cd=set(codes(gridsel(r)))
        else: cd=set(codes(pospool[r['pos']]))
        hit=r['a'] in cd; cost+=len(cd); seq.append((hit,len(cd),r))
    return seq,cost
seq,c=sim2(60); report(seq,c,'合并池+前3格n>=60')
