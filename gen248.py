import json
from collections import defaultdict
exec(open('gen243.py').read().split('base_CR=CR')[0])
from collections import defaultdict
dr=json.load(open('ao_draws.json'))
def seg_of2(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i
K=50;A=4;FW=300;BURN=300;BLK=50
out=[];cur_s=0;C=F=Rr=None
for i,r in enumerate(recs):
    if i>=BURN and (i-BURN)%BLK==0:
        tp=defaultdict(lambda: defaultdict(float));tn=defaultdict(float);rg=defaultdict(lambda: defaultdict(float));gn=defaultdict(float)
        for j in range(i):
            rr=recs[j];tp[rr['pos']][rr['a']]+=1.0;tn[rr['pos']]+=1.0
            rg[rr['hs']//10][rr['sg']]+=1.0;gn[rr['hs']//10]+=1.0
        C={}
        for p in range(1,7):
            N=tn[p];sm={s:sum(tp[p][c] for c in range(SEG[s][0],SEG[s][1]+1))/len(range(SEG[s][0],SEG[s][1]+1))/N for s in range(10)}
            C[p]={c:(tp[p][c]+K*sm[seg_of2(c)])/(N+K) for c in range(1,50)}
        Rr={g:{s:rg[g][s]/gn[g] for s in range(10)} for g in range(5)}
        Fc=defaultdict(int)
        for j in range(max(0,i-FW),i):
            for c in dr[j]['nums']:Fc[c]+=1
        m=sum(Fc.values())/49 or 1;F={c:Fc.get(c,0)/m for c in range(1,50)}
    if i<BURN: continue
    pos=r['pos'];g=r['hs']//10;gw=r['hs']%10
    if pos<=3 and g>=3 and gw<=4: sel=[0,1,8,9]
    elif pos>=5: sel=list(ns['POSPOOL'][pos])
    else:
        base=list(PJ[pos]);order=sorted(range(10),key=lambda s:-Rr[g][s]);low=min(base,key=lambda s:Rr[g][s])
        t=order[0];sel=base if t in base else [t if s==low else s for s in base]
    allc=codes(sel)
    sc=lambda c: -C[pos][c]*(1+A*(F[c]-1))
    cd=sorted(sorted(allc,key=sc)[:13])
    if cur_s>=2: cd=rescue_v(r,cd,3+cur_s)
    hh=r['a'] in cd
    out.append((r,sel,cd,hh));cur_s=0 if hh else cur_s+1
print('样本%d 命中%d %.2f%% 净%+d'%(len(out),sum(x[3] for x in out),100*sum(x[3] for x in out)/len(out),
      sum((47-len(cd)) if h else -len(cd) for r,_,cd,h in out)))
json.dump([{'d':r['d'],'p':r['p'],'pos':r['pos'],'hs':r['hs'],'a':r['a'],'cd':cd,'hit':h} for r,_,cd,h in out],open('roll_final.json','w'))
# 349 双版本
tp=defaultdict(lambda: defaultdict(float));tn=defaultdict(float);rg=defaultdict(lambda: defaultdict(float));gn=defaultdict(float)
for rr in recs:
    tp[rr['pos']][rr['a']]+=1.0;tn[rr['pos']]+=1.0;rg[rr['hs']//10][rr['sg']]+=1.0;gn[rr['hs']//10]+=1.0
C={}
for p in range(1,7):
    N=tn[p];sm={s:sum(tp[p][c] for c in range(SEG[s][0],SEG[s][1]+1))/len(range(SEG[s][0],SEG[s][1]+1))/N for s in range(10)}
    C[p]={c:(tp[p][c]+K*sm[seg_of2(c)])/(N+K) for c in range(1,50)}
RF={g:{s:rg[g][s]/gn[g] for s in range(10)} for g in range(5)}
Fc=defaultdict(int)
for j in range(len(dr)-FW,len(dr)):
    for c in dr[j]['nums']:Fc[c]+=1
m=sum(Fc.values())/49;FF={c:Fc.get(c,0)/m for c in range(1,50)}
for pos in [(4,1,1),(1,1,1)]:
    p,g,gw=pos
    base=list(PJ[p]);order=sorted(range(10),key=lambda s:-RF[g][s]);low=min(base,key=lambda s:RF[g][s]);t=order[0]
    sel=base if t in base else [t if s==low else s for s in base]
    if p<=3 and g>=3 and gw<=4: sel=[0,1,8,9]
    allc=codes(sel)
    sc2=lambda c: -C[p][c]*(1+A*(FF[c]-1))
    cd=sorted(sorted(allc,key=sc2)[:13])
    print('pos%d 段%s -> %s'%(p,sel,' '.join('%02d'%c for c in cd)))
