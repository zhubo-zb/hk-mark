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
N=len(R)
for x in R: x['tr']=int(x['d'][:4])<=2023
MO=sorted(set(x['d'][:7] for x in R))
NMO=len(MO)

def month_stat(recs):
    # recs: list of dict(pos/n, hit, k, month)
    d=defaultdict(lambda:[0,0,0,0.0])  # hit, miss, n, net
    for x in recs:
        m=x['mo']; d[m][2]+=1; d[m][3]+=47*x['hit']-x['k']
        if x['hit']: d[m][0]+=1
        else: d[m][1]+=1
    vals=list(d.values())
    return dict(per_month=len(vals), mhit=sum(v[0] for v in vals)/len(vals),
                merr=sum(v[1] for v in vals)/len(vals),
                mnet=sum(v[3] for v in vals)/len(vals),
                bad=sum(1 for v in vals if v[3]<0))

def ev(plan, tag):
    # plan: func(x)->(frozenset, k) or None
    out=[]
    for x in R:
        r=plan(x)
        if r is None: continue
        S,k=r
        out.append(dict(mo=x['d'][:7],hit=1 if x['ah'] in S else 0,k=k,tr=x['tr'],d=x['d'],p=x['p'],
                        gh=x['gh'],hk=x['hk'],pos=x['pos'],a=x['a'],ah=x['ah'],S=sorted(S)))
    n=len(out); hit=sum(o['hit'] for o in out); ct=sum(o['k'] for o in out)
    net=47*hit-ct
    tr=[o for o in out if o['tr']]; te=[o for o in out if not o['tr']]
    trnet=47*sum(o['hit'] for o in tr)-sum(o['k'] for o in tr)
    tenet=47*sum(o['hit'] for o in te)-sum(o['k'] for o in te)
    ms=month_stat(out)
    res=dict(tag=tag,n=n,hit=hit,ct=ct,net=net,hr=100.0*hit/n,k=ct/n,
             tr_ev=trnet/max(1,len(tr)),te_ev=tenet/max(1,len(te)),trn=len(tr),ten=len(te),**ms)
    print('%-22s 出手%4d 中%4d 命中%6.2f%% 均码%5.1f 净%+6d 训练%+.2f 验证%+.2f | 月%4.1f 月中%4.2f 月错%5.2f 月净%+5.1f 亏月%d/%d' % (
        tag,n,hit,res['hr'],res['k'],net,res['tr_ev'],res['te_ev'],ms['per_month'],ms['mhit'],ms['merr'],ms['mnet'],ms['bad'],ms['per_month']))
    return res,out

def pick(table_rows, m):
    # table_rows: list of (n, pct[5]) -> choose top-m heads
    order=sorted(range(5),key=lambda k:-table_rows[1][k])
    return frozenset(order[:m])

# ---------- 训练段频次表
def mat_pos(train_only=True):
    T={}
    for pos in range(1,7):
        rs=[x for x in R if x['pos']==pos and (x['tr'] if train_only else True)]
        c=[0]*5
        for x in rs: c[x['ah']]+=1
        T[pos]=(len(rs),[v/max(1,len(rs)) for v in c])
    return T
def mat_gpos(train_only=True):
    T={}
    for g in range(5):
        for pos in range(1,7):
            rs=[x for x in R if x['gh']==g and x['pos']==pos and (x['tr'] if train_only else True)]
            c=[0]*5
            for x in rs: c[x['ah']]+=1
            T[(g,pos)]=(len(rs),[v/max(1,len(rs)) for v in c])
    return T
MP_T=mat_pos(True); MP_A=mat_pos(False)
MG_T=mat_gpos(True); MG_A=mat_gpos(False)

print('=== 训练段(2020-2023) 位置 x 澳头 频次')
for pos in range(1,7):
    n,p=MP_T[pos]; print(' pos%d n=%3d '%(pos,n)+' '.join('%d头%.1f%%'%(k,100*p[k]) for k in range(5)))

def make_pos_plan(m):
    P={pos:pick((MP_T[pos][0],MP_T[pos][1]),m) for pos in range(1,7)}
    def f(x):
        S=P[x['pos']]; return (S,sum(nsz(h) for h in S))
    return f,P

def make_gpos_plan(m):
    P={}
    for g in range(5):
        for pos in range(1,7):
            n,p=MG_T[(g,pos)]
            if n<30: P[(g,pos)]=None
            else: P[(g,pos)]=pick((n,p),m)
    def f(x):
        S=P.get((x['gh'],x['pos']))
        if S is None: return None
        return (S,sum(nsz(h) for h in S))
    return f,P

print('=== 方案实测（训练段选参，验证段评估）')
R1,p1=ev(make_pos_plan(2)[0],'位置最优2头')
R2,p2=ev(make_pos_plan(1)[0],'位置最优1头')
R3,p3=ev(make_gpos_plan(2)[0],'港头×位置最优2头')
R4,p4=ev(make_gpos_plan(1)[0],'港头×位置最优1头')

# 只出手前三强位置
def sel_pos_only(P, poses, m):
    T={pos:pick((MP_T[pos][0],MP_T[pos][1]),m) for pos in poses}
    def f(x):
        if x['pos'] not in T: return None
        S=T[x['pos']]; return (S,sum(nsz(h) for h in S))
    return f
print('--- 只挑强位置出手')
R5,p5=ev(sel_pos_only(None,[1,3],2),'只在 pos1+pos3 买2头')
R6,p6=ev(sel_pos_only(None,[1],2),'只在 pos1 买2头')
R7,p7=ev(sel_pos_only(None,[1,3,4,6],2),'pos1+3+4+6 买2头')

# 港1头强格单独
def g1_only(x):
    if x['gh']==1 and x['pos']==1:
        return (frozenset([0]),9)
    return None
R8,p8=ev(g1_only,'仅港1头pos1买0头')

sch=[]
for r in [R1,R2,R3,R4,R5,R6,R7,R8]:
    sch.append([r['tag'],r])
data=dict(pos_all=[dict(pos=pos,n=MP_A[pos][0],pct=[round(100*v,2) for v in MP_A[pos][1]]) for pos in range(1,7)],
          gpos={str(k):dict(n=v[0],pct=[round(100*z,2) for z in v[1]]) for k,v in MG_A.items()},
          sch=sch,
          det=p7,
          plan={str(pos):sorted(pick((MP_T[pos][0],MP_T[pos][1]),2)) for pos in [1,3,4,6]},
          plan_all={str(pos):sorted(pick((MP_T[pos][0],MP_T[pos][1]),2)) for pos in range(1,7)},
          mp={str(pos):[round(100*v,2) for v in MP_T[pos][1]] for pos in range(1,7)})
json.dump(data,open('p21.json','w'),ensure_ascii=False,default=int)
print('saved p21.json det',len(p1))
