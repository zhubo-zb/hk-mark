import json
from collections import Counter
d=json.load(open('p27.json'))
HN=d['name']
R=sorted(d['det'],key=lambda r:r['d'])
def runs(seq,val):
    out=[];cur=None;st=None;prev=None
    for r in seq:
        if r['hit']==val:
            if cur is None: cur=1;st=r
            else: cur+=1
        else:
            if cur: out.append((cur,st,prev))
            cur=None;st=None
        prev=r
    if cur: out.append((cur,st,prev))
    return out
err=runs(R,0); win=runs(R,1)
err.sort(key=lambda z:-z[0]); win.sort(key=lambda z:-z[0])
LMAX=err[0]; WMAX=win[0]
dist=Counter(c for c,_,_ in err)
data=dict(stab=d['stab'],name=HN,sz=d['sz'],ps=d['ps'],sch=d['sch'],det=d['det'],
          lmax=[LMAX[0],LMAX[1]['d'],LMAX[2]['d']],wmax=[WMAX[0],WMAX[1]['d'],WMAX[2]['d']],
          avg_err=sum(c for c,_,_ in err)/len(err),nseg=len(err),
          dist=sorted([k,v] for k,v in dist.items()))
json.dump(data,open('p27b.json','w'),ensure_ascii=False,default=int)
print('最长连错',LMAX[0],LMAX[1]['d'],'→',LMAX[2]['d'],'| 最长连中',WMAX[0],WMAX[1]['d'],'→',WMAX[2]['d'],'| 平均',round(data['avg_err'],2))
print('分布',data['dist'])
