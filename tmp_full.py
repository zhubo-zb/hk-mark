import json
from collections import defaultdict
exec(open('gen224.py').read().split('def pick_f')[0])
dr=json.load(open('ao_draws.json'))

import json as _j
_hk=_j.load(open('hk_draws.json'));HKD={x['date']:x['sp'] for x in _hk}

# 追加 349（港彩132已于12-15先开，特13 -> pos1；澳彩特48）
if recs[-1]['p']!=349:
    recs.append(dict(d='2026-12-15',p=349,pos=1,hs=13,a=48,pa=23,sg=9))
print('recs',len(recs),'dr',len(dr))
def seg_of2(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i
def rk(d):
    cs=sorted(d,key=lambda c:d[c],reverse=True)
    return {c:(len(d)-i)/len(d) for i,c in enumerate(cs)}
def ctab(idx,k=50,win=None):
    tp=defaultdict(lambda: defaultdict(float));tn=defaultdict(float)
    lo=0 if win is None else max(0,idx-win)
    for j in range(lo,idx):
        rr=recs[j];tp[rr['pos']][rr['a']]+=1.0;tn[rr['pos']]+=1.0
    out={}
    for p in range(1,7):
        N=tn[p] or 1
        sm={s:sum(tp[p][c] for c in range(SEG[s][0],SEG[s][1]+1))/len(range(SEG[s][0],SEG[s][1]+1))/N for s in range(10)}
        out[p]={c:(tp[p][c]+k*sm[seg_of2(c)])/(N+k) for c in range(1,50)}
    return out
K=50;FW=300;BURN=300;BLK=50;WREP=0.9;W=(0.40,0.30,0.30)
LAG=[(4,0.8),(3,0.4),(5,0.2)]
WN2=0.4;WN2PM=0.2;WC0=0.09;WC3=-0.09;MW=10
PJJ={1:[0,2,3,9],2:[0,1,7,9],3:[4,5,7,3],4:[1,2,3,8],5:[2,3,4,9],6:[0,4,6,7]}
out=[];cur_s=0;CA=CB=CC=F=Rr=L1=None
for i,r in enumerate(recs):
    if i>=BURN and (i-BURN)%BLK==0:
        CA=ctab(i,K);CB=ctab(i,K,1600);CC=ctab(i,K,800)
        rg=defaultdict(lambda: defaultdict(float));gn=defaultdict(float)
        for j in range(i):
            rr=recs[j];rg[rr['hs']//10][rr['sg']]+=1.0;gn[rr['hs']//10]+=1.0
        Rr={g:{s:rg[g][s]/gn[g] for s in range(10)} for g in range(5)}
        Fc=defaultdict(int)
        for j in range(max(0,i-FW),i):
            for c in dr[j]['nums']:Fc[c]+=1
        m=sum(Fc.values())/49 or 1;F={c:Fc.get(c,0)/m for c in range(1,50)}
        L1=set(dr[i-1]['nums'])
    if i<BURN: continue
    pos=r['pos'];g=r['hs']//10
    if pos<=3 and g>=3 and r['hs']%10<=4: sel=[0,1,8,9]
    elif pos>=5: sel=list(ns['POSPOOL'][pos])
    else:
        base=list(PJJ[pos]);order=sorted(range(10),key=lambda s:-Rr[g][s]);low=min(base,key=lambda s:Rr[g][s]);t=order[0]
        sel=base if (pos==3 or t in base) else [t if s==low else s for s in base]
    allc=codes(sel)
    rA=rk({c:CA[pos][c] for c in range(1,50)});rB=rk({c:CB[pos][c] for c in range(1,50)})
    rC=rk({c:CC[pos][c] for c in range(1,50)});rF=rk({c:F[c] for c in range(1,50)})
    LP={dr[i-k2]['sp']:w for k2,w in LAG if i>=k2}
    NM=dr[i-1]['nums']
    cnt=defaultdict(int)
    for j in range(max(0,i-MW),i):
        for c in dr[j]['nums']: cnt[c]+=1
        cnt[dr[j]['sp']]+=1
    mm=max(1,MW*7/49)
    def sc(c):
        v=W[0]*rA[c]+W[1]*rB[c]+W[2]*rC[c]+rF[c]
        if c in L1: v-=WREP*rA[c]
        if c in LP: v-=LP[c]*rA[c]
        if c==NM[1]: v+=WN2*rF[c]
        elif abs(c-NM[1])==1: v+=WN2PM*rF[c]
        n=cnt[c]
        v+= WC0 if n==0 else (WC3 if n>=3 else 0.0)
        _d0=min(abs(c-dr[i-1]['sp']),49-abs(c-dr[i-1]['sp']))
        if _d0==1: v-=0.20*rA[c]
        _hs=HKD.get(r['d'])
        if _hs:
            _dh=min(abs(c-_hs),49-abs(c-_hs))
            if _dh==1: v-=0.20*rA[c]
        return -v
    orderd=sorted(allc,key=sc)
    cd=list(orderd[:12])
    cand=orderd[12:14]
    cand.sort(key=lambda c: cnt[c])
    cd.append(cand[0]);cd=sorted(cd)
    if cur_s>=2: cd=rescue_v(r,cd,3+cur_s)
    hh=r['a'] in cd
    out.append((r,sel,cd,hh));cur_s=0 if hh else cur_s+1
print('样本%d 命中%d %.2f%% 净%+d'%(len(out),sum(x[3] for x in out),100*sum(x[3] for x in out)/len(out),
      sum((47-len(cd)) if h else -len(cd) for r,_,cd,h in out)))
print('349 判定:', [ (r['d'],r['p'],r['pos'],cd,h) for r,_,cd,h in out if r['p']==349])
json.dump([{'d':r['d'],'p':r['p'],'pos':r['pos'],'hs':r['hs'],'a':r['a'],'cd':cd,'hit':h} for r,_,cd,h in out],open('roll_final15.json','w'))
# 350 期（12-16, pos2, hs 沿用13）
NXD='2026-12-16'
N=len(recs);A=ctab(N,K);B=ctab(N,K,1600);C=ctab(N,K,800)
rg=defaultdict(lambda: defaultdict(float));gn=defaultdict(float)
for rr in recs: rg[rr['hs']//10][rr['sg']]+=1.0;gn[rr['hs']//10]+=1.0
RF={g:{s:rg[g][s]/gn[g] for s in range(10)} for g in range(5)}
Fc=defaultdict(int)
for j in range(len(dr)-FW,len(dr)):
    for c in dr[j]['nums']:Fc[c]+=1
m=sum(Fc.values())/49;FF={c:Fc.get(c,0)/m for c in range(1,50)}
L1F=set(dr[-1]['nums'])
LAGF={dr[-k]['sp']:w for k,w in LAG}
print('LAGF',LAGF,'上期平码',sorted(L1F))
for p,g,gw in [(2,1,3),(1,1,3),(3,1,3)]:
    base=list(PJJ[p]);order=sorted(range(10),key=lambda s:-RF[g][s]);low=min(base,key=lambda s:RF[g][s]);t=order[0]
    sel=base if (p==3 or t in base) else [t if s==low else s for s in base]
    if p<=3 and g>=3 and gw<=4: sel=[0,1,8,9]
    allc=codes(sel)
    a1=rk({c:A[p][c] for c in range(1,50)});a2=rk({c:B[p][c] for c in range(1,50)});a3=rk({c:C[p][c] for c in range(1,50)});a4=rk({c:FF[c] for c in range(1,50)})
    NM=dr[-1]['nums']
    cntF=defaultdict(int)
    for j in range(len(dr)-MW,len(dr)):
        for c in dr[j]['nums']: cntF[c]+=1
        cntF[dr[j]['sp']]+=1
    mmF=max(1,MW*7/49)
    def s2(c):
        v=W[0]*a1[c]+W[1]*a2[c]+W[2]*a3[c]+a4[c]
        if c in L1F: v-=WREP*a1[c]
        if c in LAGF: v-=LAGF[c]*a1[c]
        if c==NM[1]: v+=WN2*a4[c]
        elif abs(c-NM[1])==1: v+=WN2PM*a4[c]
        n=cntF[c]
        v+= WC0 if n==0 else (WC3 if n>=3 else 0.0)
        _d0=min(abs(c-dr[-1]['sp']),49-abs(c-dr[-1]['sp']))
        if _d0==1: v-=0.20*a1[c]
        _hs=HKD.get(NXD)
        if _hs:
            _dh=min(abs(c-_hs),49-abs(c-_hs))
            if _dh==1: v-=0.20*a1[c]
        return v
    orderd=sorted(allc,key=s2,reverse=True)
    cd=list(orderd[:12])
    cand=orderd[12:14]
    cand.sort(key=lambda c: cntF[c])
    cd.append(cand[0]);cd=sorted(cd)
    orderd=sorted(allc,key=s2,reverse=True)
    print('pos%d 段%s 池%d码 排序:'%(p,sel,len(allc)))
    for i,c in enumerate(orderd):
        mark=' <13' if c in cd else ''
        print('   #%2d %02d %.3f%s'%(i+1,c,s2(c),mark))
