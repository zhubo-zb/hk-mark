import json,bisect,itertools
from collections import defaultdict
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
def hd(n): return 0 if n<10 else n//10
aod=[a['date'] for a in ao]
W=[]
for i in range(len(hk)-1):
    lo=bisect.bisect_right(aod,hk[i]['date']); hi=bisect.bisect_left(aod,hk[i+1]['date'])
    if hi>lo: W.append((i,lo,hi))
def nsz(h): return 9 if h==0 else 10
# 全窗口样本
full=[]
for i,lo,hi in W:
    h=hd(hk[i]['sp'])
    for j in range(lo,hi):
        full.append(dict(hh=h,ah=hd(ao[j]['sp']),d=ao[j]['date'],p=ao[j]['period'],pos=j-lo+1,k0=0))
# 排名
rank={}
for h in range(5):
    sub=[r for r in full if r['hh']==h]; n=len(sub)
    cnt=[sum(1 for r in sub if r['ah']==k) for k in range(5)]
    order=sorted(range(5),key=lambda k:-cnt[k])
    rank[str(h)]=dict(n=n,order=order,pct=[cnt[k]*100.0/n for k in range(5)])
# 买 m 个头
def ev(rows,S):
    n=len(rows); k=sum(nsz(x) for x in S); hit=sum(1 for r in rows if r['ah'] in S)
    return dict(n=n,k=k,hit=hit,hr=hit*100.0/n,net=47*hit-k*n,ev=(47*hit-k*n)*1.0/n)
fm=[]
for h in range(5):
    sub=[r for r in full if r['hh']==h]
    order=rank[str(h)]['order']
    tr=[r for r in sub if r['d']<'2024-01-01']; te=[r for r in sub if r['d']>='2024-01-01']
    for m in (1,2,3):
        S=set(order[:m]); e=ev(sub,S); e1=ev(tr,S); e2=ev(te,S)
        fm.append(dict(h=h,m=m,heads=order[:m],**e,tr_hr=e1['hr'],tr_ev=e1['ev'],te_hr=e2['hr'],te_ev=e2['ev']))
# 方案对比
BEST={0:{0,1},1:{0,3},2:{0,2},3:{3,4},4:{0,4}}
UNI ={0:{0,1},1:{0,3},2:{0,2},3:{0,4},4:{0,4}}
def scheme(mp,first_only=False):
    out=[]
    for i,lo,hi in W:
        h=hd(hk[i]['sp']); S=mp[h]
        rng=[lo] if first_only else range(lo,hi)
        for j in rng:
            k=sum(nsz(x) for x in S)
            out.append((ao[j]['date'],k,1 if hd(ao[j]['sp']) in S else 0))
    n=len(out); hit=sum(o[2] for o in out); net=sum(47*o[2]-o[1] for o in out)
    mo=defaultdict(lambda:[0,0,0])
    for o in out:
        m=o[0][:7]; mo[m][0]+=1; mo[m][1]+=o[2]; mo[m][2]+=47*o[2]-o[1]
    nm=len(mo)
    tr=[o for o in out if o[0]<'2024-01-01']; te=[o for o in out if o[0]>='2024-01-01']
    d=dict(n=n,hr=hit*100.0/n,k=sum(o[1] for o in out)*1.0/n,net=net,ev=net*1.0/n,
           per_month=n*1.0/nm,mhit=hit*1.0/nm,merr=(n-hit)*1.0/nm,mnet=net*1.0/nm,lose=sum(1 for v in mo.values() if v[2]<0),months=nm,
           tr_ev=(47*sum(o[2] for o in tr)-sum(o[1] for o in tr))*1.0/len(tr),
           te_ev=(47*sum(o[2] for o in te)-sum(o[1] for o in te))*1.0/len(te))
    return d
sch=[('A 各港头买排名前二 · 全窗口每期',scheme(BEST,False)),
     ('B 统一带 0 头 · 全窗口每期',scheme(UNI,False)),
     ('C 统一带 0 头 · 只买窗口首期',scheme(UNI,True)),
     ('D 排名前二 · 只买窗口首期',scheme(BEST,True))]
# 首期矩阵
mat={}
for h in range(5):
    sub=[r for r in full if r['hh']==h and r['pos']==1]
    mat[str(h)]={str(k):sum(1 for r in sub if r['ah']==k)*100.0/len(sub) for k in range(5)}
    mat[str(h)]['n']=len(sub)
# 位置分布
posd=[]
for p in range(1,6):
    sub=[r for r in full if r['pos']==p]
    if len(sub)<20: continue
    posd.append(dict(pos=p,n=len(sub),pct=[sum(1 for r in sub if r['ah']==k)*100.0/len(sub) for k in range(5)]))
json.dump(dict(rank=rank,fm=fm,sch=sch,mat=mat,posd=posd),open('p19_data.json','w'),ensure_ascii=False,default=int)
print('ok',len(full))
for s in sch: print(s[0],s[1]['n'],round(s[1]['hr'],2),s[1]['net'],round(s[1]['mnet'],1),round(s[1]['merr'],2))
