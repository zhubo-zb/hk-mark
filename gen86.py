import json
from bisect import bisect_left,bisect_right
from collections import defaultdict,Counter
exec(open('daily_pick.py').read().split("# ---------- 全量回测")[0])
# 全量逐期
det=[];streak=0
for r in rows:
    used=streak>=2
    cd=rescue(r,base13(r),3+streak) if used else out13(r)
    hit=r['a'] in cd
    det.append(dict(d=r['d'],p=0,pos=r['pos'],g=r['hs']//10,hsp=r['hs'],k=len(cd),
        cs=' '.join('%02d'%c for c in cd),a=r['a'],hit=hit,resc=used))
    streak=streak+1 if not hit else 0
# 期号
ao_i={ (r['date'],r['period']):r['period'] for r in ao}
for x in det: x['p']=ao_i.get((x['d'],0)) or 0
# 重取期号
k=0
for i,h in enumerate(hk):
    lo=bisect_left(aod,h['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    for j in range(lo,hi):
        det[k]['p']=ao[j]['period']; k+=1
# 连错段
runs=[];cur=[]
for x in det:
    if not x['hit']: cur.append(x)
    else:
        if len(cur)>=6: runs.append(dict(a=cur[0]['d'],b=cur[-1]['d'],n=len(cur),resc=sum(1 for y in cur if y['resc'])))
        cur=[]
if len(cur)>=6: runs.append(dict(a=cur[0]['d'],b=cur[-1]['d'],n=len(cur),resc=sum(1 for y in cur if y['resc'])))
# 月度
m=defaultdict(lambda:[0,0,0])
for x in det:
    key=x['d'][:7]; m[key][1]+=1; m[key][2]+=x['k']
    if x['hit']: m[key][0]+=1
mon=[dict(m=k,v=v[0],n=v[1],c=v[2],hit=100.0*v[0]/v[1],net=v[0]*47-v[2]) for k,v in sorted(m.items())]
n=len(det);ok=sum(1 for x in det if x['hit']);amt=sum(x['k'] for x in det)
mx=0;c=0
for x in det:
    if not x['hit']: c+=1;mx=max(mx,c)
    else: c=0
nets=[x['net'] for x in mon]
nxt=min(len(ao)-bisect_left(aod,hk[-1]['date'])+1,6)
# 当期一码
cur=rows[-1] if False else None
r=dict(d=ao[-1]['date'],pos=nxt,hs=hk[-1]['sp'],pa=ao[-1]['sp'])
cd0=base13(r)
cd=rescue(r,cd0,3+streak) if streak>=2 else out13(r)
one=max(cd0,key=lambda c:CR[nxt][c])
out=dict(det=det,runs=runs,mon=mon,
         stat=dict(n=n,ok=ok,hit=100.0*ok/n,avg=amt/n,net=ok*47-amt,mn=sum(nets)/len(nets),
                   mwin=sum(1 for x in nets if x>0),mtot=len(nets),mx=mx,c6=len(runs),
                   resc=sum(1 for x in det if x['resc'])),
         one=dict(c=one,pos=nxt,g=hk[-1]['sp']//10,hsp=hk[-1]['sp'],codes=cd,
                  cr=CR[nxt][one],p=ao[-1]['period']+1),
         last=dict(ao=ao[-1],hk=hk[-1]))
json.dump(out,open('stat86.json','w'),ensure_ascii=False,default=int)
print('期数%d 命中%.2f%% 均码%.2f 净%d 月净%.0f 最长%d 连错≥6:%d 救援期%d'%(
  n,100.0*ok/n,amt/n,ok*47-amt,sum(nets)/len(nets),mx,len(runs),out['stat']['resc']))
print('一码',one,'CR=%.2f%%'%(100*CR[nxt][one]),'下期',ao[-1]['period']+1,'pos',nxt)
print('13码',cd)
