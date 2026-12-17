import json,bisect
from collections import defaultdict
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
def hd(n): return 0 if n<10 else n//10
def nsz(h): return 9 if h==0 else 10
aod=[a['date'] for a in ao]
W=[]
for i in range(len(hk)-1):
    lo=bisect.bisect_right(aod,hk[i]['date']); hi=bisect.bisect_left(aod,hk[i+1]['date'])
    if hi>lo: W.append((i,lo,hi))
R=[]
for i,lo,hi in W:
    gh=hd(hk[i]['sp'])
    for j in range(lo,hi):
        R.append(dict(d=ao[j]['date'],p=ao[j]['period'],gh=gh,hk=hk[i]['sp'],
                      pos=min(j-lo+1,6),a=ao[j]['sp'],ah=hd(ao[j]['sp'])))
for x in R: x['tr']=int(x['d'][:4])<=2023
def month(out):
    dd=defaultdict(lambda:[0,0,0.0])
    for o in out:
        v=dd[o['mo']]; v[0]+=o['hit']; v[1]+=0 if o['hit'] else 1; v[2]+=47*o['hit']-o['k']
    vs=list(dd.values()); n=len(vs)
    return sum(v[1] for v in vs)/n, sum(v[0] for v in vs)/n, sum(v[2] for v in vs)/n, sum(1 for v in vs if v[2]<0), n
def ev(plan,tag):
    out=[]
    for x in R:
        S,k=plan(x)
        out.append(dict(mo=x['d'][:7],hit=1 if x['ah'] in S else 0,k=k,tr=x['tr'],d=x['d'],p=x['p'],
                        gh=x['gh'],hk=x['hk'],pos=x['pos'],a=x['a'],ah=x['ah'],S=sorted(S)))
    n=len(out); hit=sum(o['hit'] for o in out); ct=sum(o['k'] for o in out); net=47*hit-ct
    tr=[o for o in out if o['tr']]; te=[o for o in out if not o['tr']]
    trnet=47*sum(o['hit'] for o in tr)-sum(o['k'] for o in tr)
    tenet=47*sum(o['hit'] for o in te)-sum(o['k'] for o in te)
    merr,mhit,mnet,bad,nm=month(out)
    r=dict(tag=tag,n=n,hit=hit,ct=ct,net=net,hr=100.0*hit/n,k=ct/n,
           tr_ev=trnet/len(tr),te_ev=tenet/len(te),merr=merr,mhit=mhit,mnet=mnet,bad=bad,nm=nm)
    print('%-22s 命中%6.2f%% 均码%5.1f 净%+6d 训练%+.2f 验证%+.2f | 月出手%4.1f 月中%4.2f 月错%5.2f 月净%+5.1f 亏月%2d/%d' % (
        tag,r['hr'],r['k'],net,r['tr_ev'],r['te_ev'],n/nm,mhit,merr,mnet,bad,nm))
    return r,out
def tab(train):
    T={}
    for pos in range(1,7):
        rs=[x for x in R if x['pos']==pos and (x['tr'] if train else True)]
        c=[0]*5
        for x in rs: c[x['ah']]+=1
        T[pos]=(len(rs),c)
    return T
TT=tab(True); TA=tab(False)
def pick(T,pos,m):
    n,c=T[pos]; order=sorted(range(5),key=lambda k:-c[k]); return frozenset(order[:m])
STRONG={1,3,4}
def plan_mix(T,sp,wp):
    P={pos:(pick(T,pos,sp) if pos in STRONG else pick(T,pos,wp)) for pos in range(1,7)}
    return (lambda x:(P[x['pos']],sum(nsz(h) for h in P[x['pos']]))),P
def plan_all(T,m):
    P={pos:pick(T,pos,m) for pos in range(1,7)}
    return (lambda x:(P[x['pos']],sum(nsz(h) for h in P[x['pos']]))),P
print('=== 每期都出手 · 训练段(2020-2023)选参，验证段独立评估')
rA,pA=ev(plan_all(TT,2)[0],'每期买2头')
rB,pB=ev(plan_mix(TT,3,2)[0],'强格3头/弱格2头')
rC,pC=ev(plan_all(TT,3)[0],'每期买3头')
rD,pD=ev(plan_all(TA,2)[0],'2头(全样本选参)')
rE,pE=ev(plan_mix(TA,3,2)[0],'强3弱2(全样本选参)')
rF,pF=ev(plan_all(TA,3)[0],'3头(全样本选参)')
main=plan_mix(TT,3,2)[1]
print('=== 各位置 买1/2/3头 明细（全样本）')
PL=[]
for pos in range(1,7):
    n,c=TA[pos]
    row=dict(pos=pos,n=n,c=c)
    for m in (1,2,3):
        S=pick(TA,pos,m); k=sum(nsz(h) for h in S)
        hit=sum(1 for x in R if x['pos']==pos and x['ah'] in S)
        row['k%d'%m]=dict(heads=sorted(S),k=k,hr=100.0*hit/n,ev=(47*hit-k*n)/n)
        print(' pos%d n=%3d 买%d头 %s %d码 命中%.1f%% %+.2f/期'%(pos,n,m,'+'.join(map(str,row['k%d'%m]['heads'])),k,100.0*hit/n,(47*hit-k*n)/n))
    PL.append(row)
data=dict(sch=[[r['tag'],r] for r in [rA,rB,rC,rD,rE,rF]],pos=PL,
          main={str(p):sorted(main[p]) for p in range(1,7)},det=pB,
          posA={str(pos):[round(100*v/max(1,TA[pos][0]),2) for v in TA[pos][1]] for pos in range(1,7)})
json.dump(data,open('p24.json','w'),ensure_ascii=False,default=int)
print('saved',len(pB))
