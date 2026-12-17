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
        R.append(dict(d=ao[j]['date'],p=ao[j]['period'],gh=gh,pos=min(j-lo+1,6),a=ao[j]['sp']))
H=[(1,5),(6,9)]+[(h*10,h*10+4) for h in range(1,5)]+[(h*10+5,h*10+9) for h in range(1,5)]
H=sorted(H)
HNAME=['01-05','06-09','10-14','15-19','20-24','25-29','30-34','35-39','40-44','45-49']
HS=[set(range(a,b+1)) for a,b in H]
SZ=[len(s) for s in HS]
for x in R:
    x['hi']=[i for i,s in enumerate(HS) if x['a'] in s][0]
for x in R:
    x['tr']=int(x['d'][:4])<=2023
    x['yr']=x['d'][:4]
YR=sorted(set(x['yr'] for x in R))
def month(out):
    dd=defaultdict(lambda:[0,0,0.0])
    for o in out:
        v=dd[o['mo']]; v[0]+=o['hit']; v[1]+=0 if o['hit'] else 1; v[2]+=47*o['hit']-o['k']
    vs=list(dd.values()); n=len(vs)
    return sum(v[1] for v in vs)/n, sum(v[0] for v in vs)/n, sum(v[2] for v in vs)/n, sum(1 for v in vs if v[2]<0), n
def ev(plan,tag):
    out=[]
    for x in R:
        hs,k=plan(x)
        out.append(dict(mo=x['d'][:7],hit=1 if x['hi'] in hs else 0,k=k,tr=x['tr'],d=x['d'],p=x['p'],
                        gh=x['gh'],pos=x['pos'],a=x['a'],hi=x['hi'],S=sorted(hs)))
    n=len(out); hit=sum(o['hit'] for o in out); ct=sum(o['k'] for o in out); net=47*hit-ct
    tr=[o for o in out if o['tr']]; te=[o for o in out if not o['tr']]
    trnet=47*sum(o['hit'] for o in tr)-sum(o['k'] for o in tr)
    tenet=47*sum(o['hit'] for o in te)-sum(o['k'] for o in te)
    merr,mhit,mnet,bad,nm=month(out)
    r=dict(tag=tag,n=n,hit=hit,ct=ct,net=net,hr=100.0*hit/n,k=ct/n,
           tr_ev=trnet/len(tr),te_ev=tenet/len(te),merr=merr,mhit=mhit,mnet=mnet,bad=bad,nm=nm)
    print('%-30s 命中%6.2f%% 均码%5.2f 净%+6d 训练%+.2f 验证%+.2f | 月错%5.2f 月净%+6.1f 亏月%2d/%d' % (
        tag,r['hr'],r['k'],net,r['tr_ev'],r['te_ev'],merr,mnet,bad,nm))
    return r,out
# 稳定性：每位置每半段 逐年命中率 vs 该年基线
STAB={}
for pos in range(1,7):
    for h in range(10):
        above=0; tot=0; s=0; n=0
        for yr in YR:
            rs=[x for x in R if x['pos']==pos and x['yr']==yr]
            if len(rs)<8: continue
            c=sum(1 for x in rs if x['hi']==h)
            base=SZ[h]/49.0*len(rs)
            tot+=1
            if c>base: above+=1
        cnt=sum(1 for x in R if x['pos']==pos and x['hi']==h)
        nn=sum(1 for x in R if x['pos']==pos)
        STAB[(pos,h)]=dict(cnt=cnt,n=nn,rate=100.0*cnt/nn,above=above,tot=tot,
                           base=100.0*SZ[h]/49.0)
print('=== 逐年稳定性：各位置各半段 逐年高于基线的年数（全样本）')
for pos in range(1,7):
    row=[]
    for h in range(10):
        v=STAB[(pos,h)]
        row.append('%s:%d/%d(%.1f)'%(HNAME[h],v['above'],v['tot'],v['rate']))
    print(' pos%d '%pos+' '.join(row))
# 选稳健组合：要求 above>=5 且 rate>base，按 rate-base 排序取 4
def pick_stable(pos,k=4):
    cands=[]
    for h in range(10):
        v=STAB[(pos,h)]
        if v['above']>=5 and v['rate']>v['base']:
            cands.append((v['rate']-v['base'],h))
    cands.sort(reverse=True)
    out=[h for _,h in cands[:k]]
    if len(out)<k:
        rest=sorted([h for h in range(10) if h not in out],key=lambda h:-(STAB[(pos,h)]['rate']))
        out+=rest[:k-len(out)]
    return out
print('=== 稳健配比（只保留 7 年中至少 5 年高于基线的半段）')
PS={pos:set(pick_stable(pos,4)) for pos in range(1,7)}
for pos in range(1,7):
    nm='+'.join([HNAME[i] for i in sorted(PS[pos])])
    print('   pos%d %s 码%d'%(pos,nm,sum(SZ[i] for i in PS[pos])))
rs,bad=ev(lambda x:(PS[x['pos']],sum(SZ[i] for i in PS[x['pos']])),'稳健4半段')
# 对照：2整头（同码数）
def plan_head():
    P={}
    for pos in range(1,7):
        c=[0]*5
        for x in R:
            if x['pos']==pos: c[hd(x['a'])]+=1
        order=sorted(range(5),key=lambda k:-c[k])[:2]
        S=set()
        for h in order:
            for i,s in enumerate(HS):
                if all(hd(v)==h for v in s): S.add(i)
        P[pos]=S
    return (lambda x:(P[x['pos']],sum(SZ[i] for i in P[x['pos']]))),P
fh,Ph=plan_head(); rh,bh=ev(fh,'2整头(同码数对照)')
json.dump(dict(stab={('%d,%d'%k):v for k,v in STAB.items()},name=HNAME,sz=SZ,
               ps={str(p):sorted(PS[p]) for p in range(1,7)},sch=[[rs['tag'],rs],[rh['tag'],rh]],
               det=bad),open('p27.json','w'),ensure_ascii=False,default=int)
print('saved')
