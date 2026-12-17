import json,bisect,itertools,sys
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
yrs=[int(x['d'][:4]) for x in R]
TRAIN=[y<=2023 for y in yrs]
# ---- 位置 x 头 矩阵
print('=== A. 位置 x 澳头 频次（按位置，不分港头）')
POS=[]
for pos in sorted(set(x['pos'] for x in R)):
    rs=[x for x in R if x['pos']==pos]; n=len(rs)
    c=[0]*5
    for x in rs: c[x['ah']]+=1
    p=[100.0*v/n for v in c]
    print(' pos%d n=%4d  '%(pos,n)+'  '.join('澳%d头 %.1f%%'%(k,p[k]) for k in range(5)))
    POS.append(dict(pos=pos,n=n,pct=p))
# ---- 港头 x 位置 x 头
print('=== B. 港头 x 位置 x 澳头（每格取最优）')
GP={}
for g in range(5):
    for pos in sorted(set(x['pos'] for x in R)):
        rs=[x for x in R if x['gh']==g and x['pos']==pos]
        if len(rs)<25: GP[(g,pos)]=None; continue
        c=[0]*5
        for x in rs: c[x['ah']]+=1
        n=len(rs); p=[100.0*v/n for v in c]
        GP[(g,pos)]=dict(n=n,pct=p)
        best=max(range(5),key=lambda k:p[k])
        print(' 港%d头 pos%d n=%3d 最优澳%d头 %.1f%%  明细 '%(g,pos,n,best,p[best])+' '.join('%.1f'%v for v in p))
json.dump(dict(pos=POS,gp={str(k):v for k,v in GP.items() if v},n=N),open('g21a.json','w'),ensure_ascii=False,default=int)
# ---- 候选头集（每港头）
CAND={}
FLAG=[(x['gh'],x['ah'],y) for x,y in zip(R,TRAIN)]
for g in range(5):
    rs=[(ah,y) for (gg,ah,y) in FLAG if gg==g]; n=len(rs)
    c=[0]*5
    for ah,y in rs: c[ah]+=1
    p=[v/n for v in c]
    order=sorted(range(5),key=lambda k:-p[k])
    cs=[('不出手',frozenset())]
    for k in range(5): cs.append(('只%d头'%k,frozenset([k])))
    for i in range(5):
        for j in range(i+1,5):
            cs.append(('%d+%d'%(order[i],order[j]),frozenset([order[i],order[j]])))
    CAND[g]=(cs,rs,n,order,p)
# 每格每候选: 净/命中/出手/train/test
GRID={}
for g,(cs,rs,n,order,p) in CAND.items():
    for name,S in cs:
        k=sum(nsz(h) for h in S)
        hit=sum(1 for ah,y in rs if ah in S)
        net=47*hit-k*n
        tr=sum(1 for ah,y in rs if y and ah in S); trn=sum(1 for ah,y in rs if y)
        te=hit-tr; ten=n-trn
        trnet=47*tr-k*trn if trn else 0
        tenet=47*te-k*ten if ten else 0
        GRID[(g,name)]=dict(S=S,k=k,n=n,hit=hit,net=net,tr=tr,trn=trn,trnet=trnet,te=te,ten=ten,tenet=tenet)
# ---- 枚举组合
best=[]
keys=list(range(5))
def combos():
    lists=[CAND[g][0] for g in range(5)]
    for a in itertools.product(*[range(len(l)) for l in lists]):
        yield a
tot=0
res=[]
for a in combos():
    net=cnt=n=ct=trn_=trnet_=ten_=tenet_=0
    ok=True
    for g,ci in zip(keys,a):
        nm=CAND[g][0][ci][0]
        d=GRID[(g,nm)]
        net+=d['net']; cnt+=d['hit']; n+=d['n']; ct+=d['k']*d['n']
        trn_+=d['trn']; trnet_+=d['trnet']; ten_+=d['ten']; tenet_+=d['tenet']
    if n==0: continue
    if net<=0 or trnet_<=0 or tenet_<=0: continue
    res.append((net,n,cnt,ct,a,trnet_,tenet_))
res.sort(key=lambda z:-z[0])
print('=== C. 全枚举 %d 组合 · 净>0 且训练/验证均正 共 %d 组 · 按净排前 15'%(16**5,len(res)))
shown=0
for net,n,cnt,ct,a,trnet,tenet in res:
    if trnet<=0 or tenet<=0: continue
    nm=[CAND[g][0][a[g]][0] for g in range(5)]
    ntr=sum(GRID[(g,nm[g])]['trn'] for g in range(5))
    nte=sum(GRID[(g,nm[g])]['ten'] for g in range(5))
    hr=100.0*cnt/n
    s1=' 净%+6d 出手%4d 中%4d 命中%.2f%% 均码%.1f' % (net,n,cnt,hr,ct/n)
    s2=' 训练%+.2f/期 验证%+.2f/期' % (trnet/max(1,ntr),tenet/max(1,nte))
    s3=' | ' + ' '.join('港%d:%s' % (g,nm[g]) for g in range(5))
    print(s1+s2+s3)
    shown+=1
    if shown>=15: break
print('--- 命中率最高（净>0 且验证>0）前 10')
res2=[z for z in res if z[0]>0 and z[5]>0 and z[6]>0]
res2.sort(key=lambda z:-(z[2]*100.0/z[1]))
for net,n,cnt,ct,a,trnet,tenet in res2[:10]:
    nm=[CAND[g][0][a[g]][0] for g in range(5)]
    s1=' 命中%.2f%% 净%+6d 出手%4d 均码%.1f'%(100.0*cnt/n,net,n,ct/n)
    s2=' | '+' '.join('港%d:%s'%(g,nm[g]) for g in range(5))
    print(s1+s2)
json.dump(dict(res=[[z[0],z[1],z[2],z[3],z[4]] for z in res[:400]]),open('g21c.json','w'),default=int)
print('done')
