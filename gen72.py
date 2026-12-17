import json
from bisect import bisect_left
from collections import defaultdict,Counter
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]; sp=[r['sp'] for r in ao]
SEG=[(1,5),(6,9),(10,14),(15,19),(20,24),(25,29),(30,34),(35,39),(40,44),(45,49)]
NM=['01-05','06-09','10-14','15-19','20-24','25-29','30-34','35-39','40-44','45-49']
PJ={1:[0,2,3,9],2:[0,1,7,9],3:[0,4,5,7],4:[1,2,3,8],5:[2,3,4,9],6:[0,4,6,7]}
R={0:[12.4,7.6,9.3,12.8,11.7,7.2,8.6,11.4,9.0,10.0],1:[11.8,10.0,10.0,10.7,10.9,9.7,10.9,10.4,6.2,9.5],
   2:[10.2,9.1,9.9,8.8,10.6,9.1,10.9,12.0,6.9,12.4],3:[9.5,11.4,10.0,7.3,6.8,9.5,9.1,11.8,11.8,12.7],
   4:[13.3,11.4,9.2,8.1,7.4,8.1,9.6,10.7,10.3,11.8]}
POSPOOL={1:[1,9,7,6],2:[0,1,7,9],3:[0,4,1,5],4:[3,2,0,6],5:[2,8,9,3],6:[7,4,0,6]}
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]['sp']
    for j in range(lo,hi):
        rows.append(dict(d=ao[j]['date'],a=sp[j],gh=h//10,gw=h%10,pos=min(j-lo+1,6)))
N=len(rows); cut=int(N*.6); tr=rows[:cut]
CELLN=Counter((r['gh'],r['pos']) for r in tr)
CR={p:{c:sum(1 for r in tr if r['pos']==p and r['a']==c)/max(sum(1 for r in tr if r['pos']==p),1) for c in range(1,50)} for p in range(1,7)}
def cd(sel): return sorted(sum([list(range(SEG[i][0],SEG[i][1]+1)) for i in sel],[]))
def base(r):
    if r['pos']<=3 and r['gh']>=3 and r['gw']<=4: return set(range(1,10))|set(range(40,50))
    if r['pos']>=5: return set(cd(POSPOOL[r['pos']]))
    if CELLN[(r['gh'],r['pos'])]>=20:
        b=list(PJ[r['pos']]); low=min(b,key=lambda i:R[r['gh']][i]); t=max(range(10),key=lambda i:R[r['gh']][i])
        return set(cd(b if t in b else [t if i==low else i for i in b]))
    return set(cd(POSPOOL[r['pos']]))
det=[]
for r in rows:
    pool=sorted(sorted(base(r),key=lambda c:-CR[r['pos']][c])[:13])
    det.append((r,pool,r['a'] in pool))
# 找所有连错段
runs=[];cur=[]
for d,p,hit in det:
    if not hit: cur.append((d,p))
    else:
        if len(cur)>=6: runs.append(cur)
        cur=[]
if len(cur)>=6: runs.append(cur)
print('连错≥6期 的段共 %d 个：'%len(runs))
for rr in runs:
    print('  %s → %s 共%d期'%(rr[0][0],rr[-1][0],len(rr)))
# 解剖最长一段
long=max(runs,key=len)
print('\n最长连错段 %.0f 期 明细：'%len(long))
i0=[i for i,(d,p,h) in enumerate(det) if d['d']==long[0][0]['d']][0]
seg=det[i0-1:i0+len(long)+1]
cnt=Counter()
for d,p,hit in seg:
    segname=NM[min(d['a']//5,9)] if d['a']<50 else ''
    # 落在哪个 5 码段
    idx=0
    for k,(s0,e0) in enumerate(SEG):
        if s0<=d['a']<=e0: idx=k
    print('  %s 开%02d(%s) pos%d 港%d头 池%s %s'%(d['d'],d['a'],NM[idx],d['pos'],d['gh'],
        ' '.join('%02d'%c for c in p),'中' if hit else '错'))
    if not hit: cnt[NM[idx]]+=1
print('\n该段开奖落在哪些 5 码段：',dict(cnt))
