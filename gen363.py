
RED={1,2,7,8,12,13,18,19,23,24,29,30,34,35,40,45,46}
BLU={3,4,9,10,14,15,20,25,26,31,36,37,41,42,47,48}
def col(c):
    return 0 if c in RED else (1 if c in BLU else 2)
import json
from collections import defaultdict
exec(open('gen224.py').read().split('def pick_f')[0])
dr=json.load(open('ao_draws.json'))

import json as _j
_hk=_j.load(open('hk_draws.json'));HKD={x['date']:x['sp'] for x in _hk}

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
_QT=4;_QTM=1;_QLIM=3;_ZD=7;_ZDM=1
RCAP=34;RX=2;K=40;FW=300;BURN=300;BLK=50;WREP=0.9;W=(0.50,0.25,0.25)
LAG=[(4,0.65),(3,0.325),(5,0.1625)]
WN2=0.4;WN2PM=0.2;WC0=0.09;WC3=-0.09;MW=10;WN1=0.2;WN5=0.2
PJJ={1:[0,2,3,9],2:[0,1,7,9],3:[3,4,5,8],4:[0,2,6,8],5:[2,3,4,9],6:[0,4,6,7]}
_PX={4:[1,2,3,8],5:[2,4,7,8],6:[4,6,7,8]}
SAMPLES=[];_MOD=None;RANKS=[]
out=[];cur_s=0;CA=CB=CC=F=Rr=L1=None
_cut=int(len(rows)*0.6)
import collections as _cl
def _mt(fn,mn=30):
    tab=_cl.defaultdict(_cl.Counter)
    for _r in rows[:_cut]: tab[fn(_r)][_r['sg']]+=1
    return {k:[s for s,_ in c.most_common()] for k,c in tab.items() if c.total()>=mn}

def _bk(frac):
    import collections as _c2
    n=max(1,int(len(rows)*frac))
    tZ=_c2.defaultdict(_c2.Counter);tHK=_c2.defaultdict(_c2.Counter);tH=_c2.defaultdict(_c2.Counter)
    tZ2=_c2.defaultdict(_c2.Counter);tPZ=_c2.defaultdict(_c2.Counter);tPH=_c2.defaultdict(_c2.Counter)
    for _r in rows[:n]:
        _ps=_r['pa']; _pseg=seg_of2(_ps) if _ps else 9
        tZ[(zhi(_ps,_r['d']) if _ps else '-',_r['pos'])][_r['sg']]+=1
        tHK[_r['hs']][_r['sg']]+=1
        tH[_r['hs']//10][_r['sg']]+=1
        tZ2[(_r['hs']//10,_r['pos'])][_r['sg']]+=1
        tPZ[(_pseg,_r['pos'])][_r['sg']]+=1
        tPH[(_pseg,_r['hs']//10)][_r['sg']]+=1
    tQ1=_c2.defaultdict(_c2.Counter);tQ2=_c2.defaultdict(_c2.Counter);tQ3=_c2.defaultdict(_c2.Counter);tQ4=_c2.defaultdict(_c2.Counter)
    zD1=_c2.defaultdict(_c2.Counter);zD2=_c2.defaultdict(_c2.Counter);zD3=_c2.defaultdict(_c2.Counter);zD4=_c2.defaultdict(_c2.Counter)
    for _r in rows[:n]:
        tQ1[(_r['hs']%10,_r['pos'])][_r['a']%10]+=1
        tQ2[((_r['pa']%10) if _r['pa'] else 9,_r['pos'])][_r['a']%10]+=1
        tQ3[(_r['hs']//10,_r['pos'])][_r['a']%10]+=1
        tQ4[_r['hs']%10][_r['a']%10]+=1
        zD1[(zhi(_ps,_r['d']) if _ps else '-',_r['pos'])][zhi(_r['a'],_r['d'])]+=1
        zD2[(_r['hs']//10,_r['pos'])][zhi(_r['a'],_r['d'])]+=1
        zD3[(zhi(_ps,_r['d']) if _ps else '-',_r['hs']%10)][zhi(_r['a'],_r['d'])]+=1
        zD4[(zhi(_ps,_r['d']) if _ps else '-',_r['pos']//3)][zhi(_r['a'],_r['d'])]+=1
    f=lambda t:{k:[s for s,_ in c.most_common()] for k,c in t.items() if c.total()>=30}
    return f(tZ),f(tHK),f(tH),f(tZ2),f(tPZ),f(tPH),f(tQ1),f(tQ2),f(tQ3),f(tQ4),f(zD1),f(zD2),f(zD3),f(zD4)
_a,_b,_h,_a4,_a5,_a6,_q1,_q2,_q3,_q4,_d1,_d2,_d3,_d4=_bk(0.6)
TOPS={'Z':_a,'HK':_b}
HKH=_h; TZ2=_a4; TPZ=_a5; TPH=_a6; TQ1=_q1; TQ2=_q2; TQ3=_q3; TQ4=_q4; ZD1=_d1; ZD2=_d2; ZD3=_d3; ZD4=_d4
for i,r in enumerate(recs):
    if i>=BURN and (i-BURN)%200==0 and len(SAMPLES)>300:
        import numpy as _np
        from sklearn.linear_model import LogisticRegression as _LR
        _X=[];_Y=[]
        for _f,_l in SAMPLES[-600:]:
            _X.extend(_f);_Y.extend(_l)
        _MOD=_LR(max_iter=200,C=1.0).fit(_np.array(_X),_np.array(_Y))
    if i>=BURN and (i-BURN)%BLK==0:
        _t1,_t2,_t3,_t4,_t5,_t6,_q1,_q2,_q3,_q4,_d1,_d2,_d3,_d4=_bk((i+BURN)/len(rows)); TOPS={'Z':_t1,'HK':_t2}; HKH=_t3; TZ2=_t4; TPZ=_t5; TPH=_t6; TQ1=_q1; TQ2=_q2; TQ3=_q3; TQ4=_q4; ZD1=_d1; ZD2=_d2; ZD3=_d3; ZD4=_d4; ZD1=_d1; ZD2=_d2; ZD3=_d3; ZD4=_d4
    if i>=BURN and (i-BURN)%BLK==0:
        CA=ctab(i,K);CB=ctab(i,K,1600);CC=ctab(i,K,800)
        rg=defaultdict(lambda: defaultdict(float));gn=defaultdict(float)
        for j in range(i):
            rr=recs[j];rg[rr['hs']//10][rr['sg']]+=1.0;gn[rr['hs']//10]+=1.0
        Rr={g:{s:rg[g][s]/gn[g] for s in range(10)} for g in range(5)}
        rs=defaultdict(float);tt=0.0
        for j in range(max(0,i-1600),i): rs[recs[j]['sg']]+=1.0; tt+=1.0
        Rr={g:{s:(0.3*rs[s]/tt+0.7*(rg[g][s]/gn[g])) for s in range(10)} for g in range(5)}
        Fc=defaultdict(int)
        for j in range(max(0,i-FW),i):
            for c in dr[j]['nums']:Fc[c]+=1
        m=sum(Fc.values())/49 or 1;F={c:Fc.get(c,0)/m for c in range(1,50)}
        L1=set(dr[i-1]['nums'])
    if i<BURN: continue
    pos=r['pos'];g=r['hs']//10
    _zk0=(zhi(r['pa'],r['d']) if r['pa'] else '-',r['pos'])
    _pseg0=seg_of2(r['pa']) if r['pa'] else 9
    _pv={}
    for _l in (TOPS['Z'].get(_zk0,[]), TZ2.get((g,pos),[]), TPZ.get((_pseg0,pos),[]), TPH.get((_pseg0,g),[])):
        for _i,_s in enumerate(_l[:6]): _pv[_s]=_pv.get(_s,0.0)+1.0/(1+_i)
    _vs=sorted(_pv,key=lambda s:-_pv[s])[:5]
    if pos<=2 and len(_vs)>=3: sel=_vs
    elif pos<=3 and g>=3 and r['hs']%10<=4: sel=[0,1,8,9]
    elif pos>=5: sel=list(_PX[pos]) if pos in _PX else list(ns['POSPOOL'][pos])
    else:
        base=list(PJJ[pos]);order=sorted(range(10),key=lambda s:-Rr[g][s]);low=min(base,key=lambda s:Rr[g][s]);t=order[0]
        sel=base if (pos==3 or t in base) else [t if s==low else s for s in base]
    if cur_s>=2 and 5 not in sel and len(sel)>=4:
        _hi=max(sel,key=lambda s:sum(CA[pos][c] for c in range(SEG[s][0],SEG[s][1]+1))); sel=[(5 if s==_hi else s) for s in sel]
    _zl2=TOPS['Z'].get((zhi(r['pa'],r['d']) if r['pa'] else '-',r['pos']),[])
    _z0=[s2 for s2 in _zl2 if s2 not in sel]
    _add=([_z0[0]] if _z0 else [])
    if pos==1 and seg_of2(r['hs']) not in sel and seg_of2(r['hs']) not in _add: _add=_add+[seg_of2(r['hs'])]
    if pos==1: _add=_add+[t for t in _z0 if t not in _add][:1]
    if pos==2: _add=_add+[t for t in _z0 if t not in _add][:1]
    if pos==4 and seg_of2(r['hs']) not in sel and seg_of2(r['hs']) not in _add: _add=_add+[seg_of2(r['hs'])]
    if pos==3 and seg_of2(r['hs']) not in sel and seg_of2(r['hs']) not in _add: _add=_add+[seg_of2(r['hs'])]
    allc=codes(sel+_add+([s2 for s2 in _z0 if s2 not in _add][:1] if pos==3 else []))
    if pos==1: allc=list(range(1,50))
    rA=rk({c:CA[pos][c] for c in range(1,50)});rB=rk({c:CB[pos][c] for c in range(1,50)})
    rC=rk({c:CC[pos][c] for c in range(1,50)});rF=rk({c:F[c] for c in range(1,50)})
    LP={dr[i-k2]['sp']:w for k2,w in LAG if i>=k2}
    NM=dr[i-1]['nums']
    cnt=defaultdict(int)
    for j in range(max(0,i-MW),i):
        for c in dr[j]['nums']: cnt[c]+=1
        cnt[dr[j]['sp']]+=1
    mm=max(1,MW*7/49)
    _zk=(zhi(r['pa'],r['d']) if r['pa'] else '-',r['pos'])
    _zl=TOPS['Z'].get(_zk,[])
    _z2=TZ2.get((r['hs']//10,r['pos']),[])
    _zp=TPZ.get((seg_of2(r['pa']) if r['pa'] else 9,r['pos']),[])
    _zph=TPH.get((seg_of2(r['pa']) if r['pa'] else 9,r['hs']//10),[])
    _hkl=HKH.get(r['hs']//10,[])
    _txl=TOPS['HK'].get(r['hs'],[])
    def sc(c):
        _w=(0.65,0.25,0.1) if pos>=3 else (W[0],W[1],W[2])
        v=_w[0]*rA[c]+_w[1]*rB[c]+_w[2]*rC[c]+rF[c]
        if c in L1: v-=WREP*rA[c]
        if c in LP: v-=LP[c]*rA[c]
        if c==NM[1]: v+=WN2*rF[c]
        elif abs(c-NM[1])==1: v+=WN2PM*rF[c]
        if c==NM[0]: v+=WN1*rF[c]
        if c==NM[4]: v+=WN5*rF[c]
        n=cnt[c]
        v+= WC0 if n==0 else (WC3 if n>=3 else 0.0)
        pass
        _d0=min(abs(c-dr[i-1]['sp']),49-abs(c-dr[i-1]['sp']))
        if _d0==1: v-=0.20*rA[c]
        _hs=HKD.get(r['d'])
        if _hs:
            _dh=min(abs(c-_hs),49-abs(c-_hs))
            if _dh==1: v-=0.20*rA[c]

        _tail=dr[i-1]['sp']%10
        if c%10==_tail: v+=0.1*rF[c]
        _sg2=seg_of2(c)
        v+=1.2*(1.0-(_zl.index(_sg2) if _sg2 in _zl else 10)/10.0)
        v+=0.5*(1.0-(_hkl.index(_sg2) if _sg2 in _hkl else 12)/12.0)
        v+=2.6*(1.0-(_txl.index(_sg2) if _sg2 in _txl else 12)/12.0)
        v+=0.6*(1.0-(_z2.index(_sg2) if _sg2 in _z2 else 10)/10.0)
        v+=1.2*(1.0-(_zp.index(_sg2) if _sg2 in _zp else 10)/10.0)
        return -v
    _qv={}
    for _lq in (TQ1.get((r['hs']%10,pos),[]),TQ2.get(((r['pa']%10) if r['pa'] else 9,pos),[]),TQ3.get((g,pos),[]),TQ4.get(r['hs']%10,[])):
        for _iq,_tq in enumerate(_lq[:6]): _qv[_tq]=_qv.get(_tq,0.0)+1.0/(1+_iq)
    _tops_tails=sorted(_qv,key=lambda t:-_qv[t])[:_QT]
    _zv={}
    for _lz in (ZD1.get((zhi(r['pa'],r['d']) if r['pa'] else '-',pos),[]),ZD2.get((g,pos),[]),ZD3.get((zhi(r['pa'],r['d']) if r['pa'] else '-',r['hs']%10),[]),ZD4.get((zhi(r['pa'],r['d']) if r['pa'] else '-',pos//3),[])):
        for _iz,_zz in enumerate(_lz[:6]): _zv[_zz]=_zv.get(_zz,0.0)+1.0/(1+_iz)
    _zodis=sorted(_zv,key=lambda z:-_zv[z])[:_ZD]
    _FE=[]
    for _c in range(1,50):
        _sgg=seg_of2(_c); _zg=zhi(_c,r['d'])
        _FE.append([rA[_c],rB[_c],rC[_c],rF[_c],min(cnt[_c],5)/5.0,1.0 if _c in L1 else 0.0,
          (_zl.index(_sgg)/10.0 if _sgg in _zl else -1.0),
          (_hkl.index(_sgg)/12.0 if _sgg in _hkl else -1.0),
          (_txl.index(_sgg)/12.0 if _sgg in _txl else -1.0),
          (_z2.index(_sgg)/10.0 if _sgg in _z2 else -1.0),
          (_zp.index(_sgg)/10.0 if _sgg in _zp else -1.0),
          (_tops_tails.index(_c%10)/10.0 if _c%10 in _tops_tails else -1.0),
          (_zodis.index(_zg)/12.0 if _zg in _zodis else -1.0),
          _sgg/9.0,(_c%10)/9.0,(r['hs']//10)/4.0,r['pos']/6.0,CA[pos][_c]])
    _LA=[1.0 if _c==r['a'] else 0.0 for _c in range(1,50)]
    SAMPLES.append((_FE,_LA))
    _MP=None
    if _MOD is not None:
        import numpy as _np
        _MP=_MOD.predict_proba(_np.array(_FE))[:,1]
    orderd=sorted(allc,key=sc)
    if _ZDM>=1:
        _zc=[c for c in orderd if zhi(c,r['d']) in _zodis]
        if len(_zc)>=6: orderd=_zc+[c for c in orderd if zhi(c,r['d']) not in _zodis]
    if _QTM==1 and pos<=_QLIM:
        _in=[c for c in orderd if c%10 in _tops_tails]
        if len(_in)>=8: orderd=_in+[c for c in orderd if c%10 not in _tops_tails]
    elif _QTM==2:
        _in=[c for c in orderd if c%10 in _tops_tails]
        if len(_in)>=8: orderd=_in
    if cur_s>=2:
        _s5=sorted([c for c in range(25,30) if c in set(allc)],key=lambda x:-CA[pos][x])[:2]
        _rest=[c for c in orderd if c not in set(_s5)]
        orderd=_s5+_rest
    cd=list(orderd[:12])
    cand=orderd[12:21]
    cand.sort(key=lambda c: cnt[c])
    _n=25
    if pos==2: _n=19
    elif pos==3: _n=17
    elif pos==4: _n=18
    elif pos==5: _n=16
    elif pos==6: _n=12
    cd=list(orderd[:_n])
    _mpmx=max(_MP) if _MP is not None else 0.0
    _rk=(orderd.index(r['a'])+1) if r['a'] in orderd else 0
    RANKS.append((r['d'],r['p'],pos,round(_mpmx,4),_rk,len(orderd),cur_s))
    _ex=[c for c in sorted(range(1,50),key=lambda c: sc(c)-0.40*(1.0-(_zl2.index(seg_of2(c)) if seg_of2(c) in _zl2 else 10)/10.0)) if c not in cd][:4]
    cd=sorted(set(cd)|set(_ex))
    if cur_s>=1:
        _p=set(cd)
        _v={}
        for _lst in (TOPS['Z'].get((zhi(r['pa'],r['d']) if r['pa'] else '-',r['pos']),[])[:(10+cur_s)], HKH.get(r['hs']//10,[])[:10], TOPS['HK'].get(r['hs'],[])[:10]):
            for _i,_s in enumerate(_lst[:5]):
                _v[_s]=_v.get(_s,0.0)+(1.0/(1+_i))
        _ord=sorted(_v.items(),key=lambda x:-x[1])
        _full=None
        for _s,_sc2 in _ord:
            if _s in sel: continue
            _seg=set(range(SEG[_s][0],SEG[_s][1]+1))
            if not (_seg & _p):
                if len(_p|_seg)<=RCAP: _p|=_seg
                elif _full is None: _full=_seg
        if _full and len(_p)<RCAP+RX:
            for _c in sorted([c for c in _full if c not in _p],key=sc)[:RX]:
                _p.add(_c)
        cd=sorted(_p)
    hh=r['a'] in cd
    out.append((r,sel,cd,hh,cur_s));cur_s=0 if hh else cur_s+1
json.dump(RANKS,open('rankdump.json','w'))
print('样本%d 命中%d %.2f%% 净%+d'%(len(out),sum(x[3] for x in out),100*sum(x[3] for x in out)/len(out),
      sum((47-len(cd)) if h else -len(cd) for r,_,cd,h,_ in out)))
json.dump([{'d':r['d'],'p':r['p'],'pos':r['pos'],'hs':r['hs'],'a':r['a'],'cd':cd,'hit':h,'rs':(cs>=1)} for r,_,cd,h,cs in out],open('roll_final60.json','w'))
for k in range(4,7):
    sub=[x for x in out if x[0]['pos']==k]
    print('pos%d %d/%d %.1f%%'%(k,sum(x[3] for x in sub),len(sub),100*sum(x[3] for x in sub)/len(sub)))
s26=[x for x in out if x[0]['d']>'2026-01-01']
print('2026 %d/%d %.2f%%'%(sum(x[3] for x in s26),len(s26),100*sum(x[3] for x in s26)/len(s26)))
