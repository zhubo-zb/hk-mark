import json, re
from collections import defaultdict
exec(open('gen243.py').read().split('base_CR=CR')[0])
dr=json.load(open('ao_draws.json'))
def seg_of2(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i
A=8; K=50; FW=300; BURN=300; BLK=50
out=[];cur_s=0;C=None;F=None
for i,r in enumerate(recs):
    if i>=BURN and (i-BURN)%BLK==0:
        tp=defaultdict(lambda: defaultdict(float));tn=defaultdict(float)
        for j in range(i):
            tp[recs[j]['pos']][recs[j]['a']]+=1.0; tn[recs[j]['pos']]+=1.0
        C={}
        for p in range(1,7):
            N=tn[p]
            sm={s: sum(tp[p][c] for c in range(SEG[s][0],SEG[s][1]+1))/len(range(SEG[s][0],SEG[s][1]+1))/N for s in range(10)}
            C[p]={c:(tp[p][c]+K*sm[seg_of2(c)])/(N+K) for c in range(1,50)}
        Fc=defaultdict(int)
        for j in range(max(0,i-FW),i):
            for c in dr[j]['nums']: Fc[c]+=1
        m=sum(Fc.values())/49 or 1
        F={c:Fc.get(c,0)/m for c in range(1,50)}
    if i<BURN: continue
    sel=pick_f(r['pos'], r['hs']//10, r['hs']%10, {1,2,3})[1]
    pool=sorted(trim(r['pos'],codes(sel)))
    sc=lambda c: -C[r['pos']][c]*(1+A*(F[c]-1))
    cd=sorted(sorted(pool,key=sc)[:11]+sorted([c for c in range(1,50) if c not in pool],key=sc)[:2])
    if cur_s>=2: cd=rescue_v(r, pool, 3+cur_s)
    hh=r['a'] in cd
    out.append((r,sel,cd,hh))
    cur_s=0 if hh else cur_s+1
print('样本',len(out),'命中',sum(x[3] for x in out),'%.2f%%'%(100*sum(x[3] for x in out)/len(out)),
      '净%+d'%sum((47-len(cd)) if h else -len(cd) for r,_,cd,h in out))
json.dump([{'d':r['d'],'p':r['p'],'pos':r['pos'],'hs':r['hs'],'a':r['a'],'sel':sel,'cd':cd,'hit':h} for r,sel,cd,h in out],
          open('roll_data.json','w'))
