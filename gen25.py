import json,bisect
from collections import defaultdict
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
def hd(n): return 0 if n<10 else n//10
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
                      pos=min(j-lo+1,6),a=ao[j]['sp']))
for x in R: x['tr']=int(x['d'][:4])<=2023
# 10 段
SEG=[]
for n in range(1,50):
    SEG.append(((n-1)//5))
NSEG=10
def seg(n): return (n-1)//5
for x in R: x['sg']=seg(x['a'])
def month(out):
    dd=defaultdict(lambda:[0,0,0.0])
    for o in out:
        v=dd[o['mo']]; v[0]+=o['hit']; v[1]+=0 if o['hit'] else 1; v[2]+=47*o['hit']-o['k']
    vs=list(dd.values()); n=len(vs)
    return sum(v[1] for v in vs)/n, sum(v[0] for v in vs)/n, sum(v[2] for v in vs)/n, sum(1 for v in vs if v[2]<0), n
SZ=[5]*NSEG; SZ[9]=4
def sev(plan,tag):
    out=[]
    for x in R:
        S=plan(x)
        if S is None: continue
        k=sum(SZ[s] for s in S)
        out.append(dict(mo=x['d'][:7],hit=1 if x['sg'] in S else 0,k=k,tr=x['tr'],d=x['d'],p=x['p'],
                        gh=x['gh'],hk=x['hk'],pos=x['pos'],a=x['a'],S=sorted(S)))
    n=len(out); hit=sum(o['hit'] for o in out); ct=sum(o['k'] for o in out); net=47*hit-ct
    tr=[o for o in out if o['tr']]; te=[o for o in out if not o['tr']]
    trnet=47*sum(o['hit'] for o in tr)-sum(o['k'] for o in tr)
    tenet=47*sum(o['hit'] for o in te)-sum(o['k'] for o in te)
    merr,mhit,mnet,bad,nm=month(out)
    r=dict(tag=tag,n=n,hit=hit,ct=ct,net=net,hr=100.0*hit/n,k=ct/n,
           tr_ev=trnet/len(tr),te_ev=tenet/len(te),merr=merr,mhit=mhit,mnet=mnet,bad=bad,nm=nm)
    print('%-26s 出手%4d 命中%6.2f%% 均码%5.1f 净%+6d 训练%+.2f 验证%+.2f | 月出手%4.1f 月中%4.2f 月错%5.2f 月净%+5.1f 亏月%2d/%d' % (
        tag,n,r['hr'],r['k'],net,r['tr_ev'],r['te_ev'],n/nm,mhit,merr,mnet,bad,nm))
    return r,out
def tab(train):
    T={}
    for pos in range(1,7):
        rs=[x for x in R if x['pos']==pos and (x['tr'] if train else True)]
        c=[0]*NSEG
        for x in rs: c[x['sg']]+=1
        T[pos]=(len(rs),c)
    return T
TT=tab(True); TA=tab(False)
print('=== 位置 x 5码段 分布（全样本）')
for pos in range(1,7):
    n,c=TA[pos]; p=[100.0*v/max(1,n) for v in c]
    print(' pos%d n=%3d '%(pos,n)+' '.join('%2d-%02d:%.1f'%(s*5+1 if s else 1,(s+1)*5) for s in range(0,1)) if False else '')
    print('   pos%d n=%3d '%(pos,n)+'  '.join('S%d %.1f'%(s,p[s]) for s in range(NSEG)))
print('   随机基线: 5码段 10.20%  末段S9(46-49) 8.16%')
def pseg(T,pos,m):
    n,c=T[pos]; order=sorted(range(NSEG),key=lambda s:-c[s])
    return frozenset(order[:m])
def plan_seg(T,m):
    P={pos:pseg(T,pos,m) for pos in range(1,7)}
    return lambda x: P[x['pos']],P
print('=== 每期必出手 · 5码段方案')
r1,p1=sev(plan_seg(TT,4)[0],'每位置买4段(训练选参)')
r2,p2=sev(plan_seg(TT,5)[0],'每位置买5段(训练选参)')
r3,p3=sev(plan_seg(TA,4)[0],'每位置买4段(全样本)')
r4,p4=sev(plan_seg(TA,5)[0],'每位置买5段(全样本)')
print('=== 对照：每位置买2整头')
SZ2=[9 if s==0 else 10 for s in range(1)]
def phead(T,pos,m):
    n,c=T[pos]; order=sorted(range(5),key=lambda k:-c[k])[:m]
    return frozenset(order)
json.dump(dict(seg={str(pos):[round(100*v/max(1,TA[pos][0]),2) for v in TA[pos][1]] for pos in range(1,7)},
              segn={str(pos):TA[pos][0] for pos in range(1,7)},
              sched=[[r['tag'],r] for r in [r1,r2,r3,r4]],
              plan4={str(pos):sorted(pseg(TA,pos,4)) for pos in range(1,7)},
              plan5={str(pos):sorted(pseg(TA,pos,5)) for pos in range(1,7)},
              det=p3),open('p23.json','w'),ensure_ascii=False,default=int)
print('done',len(p3))
