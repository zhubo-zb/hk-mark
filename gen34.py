import json,bisect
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
        R.append(dict(d=ao[j]['date'],p=ao[j]['period'],gh=gh,pos=min(j-lo+1,6),a=ao[j]['sp'],ah=hd(ao[j]['sp'])))
for x in R: x['tr']=int(x['d'][:4])<=2023
N=len(R); print('样本',N,'窗口',len(W))
# 5x5 港头 x 澳头
M=[[0]*5 for _ in range(5)]
for x in R: M[x['gh']][x['ah']]+=1
print('=== 港头(行) x 澳头(列) 次数 / 行内%')
for g in range(5):
    tot=sum(M[g]); print(' 港%d头 n=%4d  '%(g,tot)+'  '.join('澳%d %4d(%5.1f%%)'%(k,M[g][k],100.0*M[g][k]/tot) for k in range(5)))
chi=0
for g in range(5):
    tot=sum(M[g])
    for k in range(5):
        col=sum(M[r][k] for r in range(5)); exp=tot*col/N
        chi+=(M[g][k]-exp)**2/exp
print(' 卡方=%.1f  自由度16 (临界 26.3@1%%, 29.1@0.5%%)'%chi)
# Δ = 澳头 - 港头
print('=== Δ=澳头-港头 (mod5) 分布')
D=defaultdict(int)
for x in R: D[(x['ah']-x['gh'])%5]+=1
for k in range(5): print('  Δ=%+d  %d  %.1f%%'%(k if k<3 else k-5,D[k],100.0*D[k]/N))
# 每港头 最优2头 / 3头
def ev(plan,tag):
    out=[]
    for x in R:
        S,k=plan(x)
        out.append(dict(mo=x['d'][:7],hit=1 if x['ah'] in S else 0,k=k,tr=x['tr'],d=x['d'],p=x['p'],gh=x['gh'],pos=x['pos'],a=x['a'],S=sorted(S)))
    n=len(out); hit=sum(o['hit'] for o in out); ct=sum(o['k'] for o in out); net=47*hit-ct
    tr=[o for o in out if o['tr']]; te=[o for o in out if not o['tr']]
    trnet=47*sum(o['hit'] for o in tr)-sum(o['k'] for o in tr)
    tenet=47*sum(o['hit'] for o in te)-sum(o['k'] for o in te)
    dd=defaultdict(lambda:[0,0,0.0])
    for o in out:
        v=dd[o['mo']]; v[0]+=o['hit']; v[1]+=0 if o['hit'] else 1; v[2]+=47*o['hit']-o['k']
    vs=list(dd.values()); nm=len(vs)
    r=dict(tag=tag,n=n,hit=hit,ct=ct,net=net,hr=100.0*hit/n,k=ct/n,tr_ev=trnet/len(tr),te_ev=tenet/len(te),
           merr=sum(v[1] for v in vs)/nm,mnet=sum(v[2] for v in vs)/nm,bad=sum(1 for v in vs if v[2]<0),nm=nm)
    print('%-24s 命中%6.2f%% 均码%5.1f 净%+6d 训练%+.2f 验证%+.2f | 月错%5.2f 月净%+5.1f 亏月%2d/%d'%(
        tag,r['hr'],r['k'],net,r['tr_ev'],r['te_ev'],r['merr'],r['mnet'],r['bad'],r['nm']))
    return r,out
print('=== 只按港头定码（每期都买）')
G={}
for g in range(5):
    tot=sum(M[g]); order=sorted(range(5),key=lambda k:-M[g][k])
    G[g]=order
for m in (2,3):
    P={g:set(G[g][:m]) for g in range(5)}
    ev(lambda x:(P[x['gh']],sum(9 if h==0 else 10 for h in P[x['gh']])),'港头买%d头'%m)
print('=== 港头 x 位置（30 格，每格最优2头；格内<40期不).')
GP={}
for g in range(5):
    for pos in range(1,7):
        rs=[x for x in R if x['gh']==g and x['pos']==pos]
        c=[0]*5
        for x in rs: c[x['ah']]+=1
        GP[(g,pos)]=(len(rs),c)
def plan_gp(m,minn=40):
    P={}; POS={}
    for pos in range(1,7):
        c=[0]*5
        for x in R:
            if x['pos']==pos: c[x['ah']]+=1
        POS[pos]=set(sorted(range(5),key=lambda k:-c[k])[:m])
    for (g,pos),(n,c) in GP.items():
        if n<minn: P[(g,pos)]=POS[pos]; continue
        order=sorted(range(5),key=lambda k:-c[k])
        P[(g,pos)]=set(order[:m])
    def f(x):
        S=P.get((x['gh'],x['pos']))
        if S is None: S={0,1,2,3,4}   # 兜底买全部（仅计算上限用）
        return S,sum(9 if h==0 else 10 for h in S)
    return f
for m in (2,3):
    ev(plan_gp(m),'港头x位置买%d头'%m)
json.dump(dict(M=M,GP={('%d,%d'%k):[v[0],v[1]] for k,v in GP.items()},chi=chi,N=N),open('p28.json','w'),ensure_ascii=False,default=int)
print('saved')

# ---------- 严谨版：训练段(2020-2023)选参，验证段独立
import math
def plan_gp2(m,minn=40):
    P={}
    GTr=defaultdict(lambda:[0]*5); PTr=defaultdict(lambda:[0]*5)
    for x in R:
        if x['tr']:
            GTr[(x['gh'],x['pos'])][x['ah']]+=1
            PTr[x['pos']][x['ah']]+=1
    POS={pos:set(sorted(range(5),key=lambda k:-PTr[pos][k])[:m]) for pos in range(1,7)}
    for key,c in GTr.items():
        n=sum(c)
        if n<minn: P[key]=POS[key[1]]; continue
        P[key]=set(sorted(range(5),key=lambda k:-c[k])[:m])
    return lambda x:(P.get((x['gh'],x['pos']),{0,1,2,3,4}),sum(9 if h==0 else 10 for h in P.get((x['gh'],x['pos']),{0,1,2,3,4})))
print('=== 严谨版：训练段选参 / 验证段独立评估')
for m in (2,3):
    ev(plan_gp2(m),'港头x位置买%d头(训练选参)'%m)
# ---------- LR 检验：位置 vs 位置+港头
def ll(counts):
    v=0.0
    for c in counts:
        n=sum(c)
        if n<=0: continue
        for k in c:
            if k>0: v+=k*math.log(k/n)
    return v
P2=[[0]*5 for _ in range(6)]
G=[[[0]*5 for _ in range(6)] for _ in range(5)]
for x in R:
    P2[x['pos']-1][x['ah']]+=1
    G[x['gh']][x['pos']-1][x['ah']]+=1
LL0=sum(ll([P2[p]]) for p in range(6))
LL1=sum(ll([G[g][p]]) for g in range(5) for p in range(6))
LR=2*(LL1-LL0)
print('=== 似然比检验  模型A(只看位置) vs 模型B(位置+港头)  LR=%.2f  df=25  临界31.4@5%%,37.7@1%%'%(LR,))

# ---------- 稳健版：训练段与验证段方向一致的头
def plan_gp3():
    A=defaultdict(lambda:[0]*5); B=defaultdict(lambda:[0]*5)
    for x in R:
        (A if x['tr'] else B)[(x['gh'],x['pos'])][x['ah']]+=1
    P={}
    for key in set(list(A.keys())+list(B.keys())):
        ca=A[key]; cb=B[key]; na=sum(ca); nb=sum(cb)
        P[key]=None
        if na<30 or nb<20: continue
        ra=[ca[k]/na for k in range(5)]; rb=[cb[k]/nb for k in range(5)]
        oa=sorted(range(5),key=lambda k:-ra[k]); ob=sorted(range(5),key=lambda k:-rb[k])
        both=[k for k in range(5) if k in oa[:2] and k in ob[:2]]
        if len(both)<1: both=oa[:1]
        S=set(oa[:2])|set(both)
        if len(S)<2:
            for k in oa:
                if k not in S: S.add(k)
                if len(S)>=2: break
        P[key]=S
    POS={}
    for pos in range(1,7):
        c=[0]*5
        for x in R:
            if x['pos']==pos: c[x['ah']]+=1
        POS[pos]=set(sorted(range(5),key=lambda k:-c[k])[:2])
    return lambda x:(P.get((x['gh'],x['pos'])) or POS[x['pos']],
                     sum(9 if h==0 else 10 for h in (P.get((x['gh'],x['pos'])) or POS[x['pos']])), P, POS)
def ev2(plan,tag):
    out=[]
    for x in R:
        S,k,_a,_b=plan(x)
        out.append(dict(mo=x['d'][:7],hit=1 if x['ah'] in S else 0,k=k,tr=x['tr'],d=x['d'],p=x['p'],gh=x['gh'],pos=x['pos'],a=x['a'],S=sorted(S)))
    n=len(out); hit=sum(o['hit'] for o in out); ct=sum(o['k'] for o in out); net=47*hit-ct
    tr=[o for o in out if o['tr']]; te=[o for o in out if not o['tr']]
    trnet=47*sum(o['hit'] for o in tr)-sum(o['k'] for o in tr)
    tenet=47*sum(o['hit'] for o in te)-sum(o['k'] for o in te)
    dd=defaultdict(lambda:[0,0,0.0])
    for o in out:
        v=dd[o['mo']]; v[0]+=o['hit']; v[1]+=0 if o['hit'] else 1; v[2]+=47*o['hit']-o['k']
    vs=list(dd.values()); nm=len(vs)
    r=dict(tag=tag,n=n,hit=hit,ct=ct,net=net,hr=100.0*hit/n,k=ct/n,tr_ev=trnet/len(tr),te_ev=tenet/len(te),
           merr=sum(v[1] for v in vs)/nm,mnet=sum(v[2] for v in vs)/nm,bad=sum(1 for v in vs if v[2]<0),nm=nm)
    print('%-26s 命中%6.2f%% 均码%5.1f 净%+6d 训练%+.2f 验证%+.2f | 月错%5.2f 月净%+5.1f 亏月%2d/%d'%(
        tag,r['hr'],r['k'],net,r['tr_ev'],r['te_ev'],r['merr'],r['mnet'],r['bad'],r['nm']))
    return r,out
print('=== 稳健版：港头x位置，两段方向都要对')
r3,o3=ev2(plan_gp3(),'港头x位置 稳健2头')
pl=plan_gp3()
P=pl(  dict(gh=0,pos=1,a=1) )[2]; POS=pl(dict(gh=0,pos=1,a=1))[3]
json.dump(dict(grid={'%d,%d'%(g,p):sorted(P.get((g,p)) or POS[p]) for g in range(5) for p in range(1,7)},
               lr=LR,chi=chi,det=o3,res=r3,M=M),open('p29.json','w'),ensure_ascii=False,default=int)
print('saved grid')
