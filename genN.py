# [fix 2026-12-16] SGIDX 原先只在 daily_pick.py 定义，新期写入时必抛 NameError；此处补齐
SGIDX = lambda c: min((c - 1) // 5, 9)

RED={1,2,7,8,12,13,18,19,23,24,29,30,34,35,40,45,46}
BLU={3,4,9,10,14,15,20,25,26,31,36,37,41,42,47,48}
def col(c):
    return 0 if c in RED else (1 if c in BLU else 2)
import os,json,bisect,datetime,time
from collections import defaultdict
from collections import defaultdict as _dd
exec(open('gen224.py').read().split('def pick_f')[0])
_hk=json.load(open('hk_draws.json'))
HKD={x['date']:x['sp'] for x in _hk}
dr=json.load(open('ao_draws.json'))
_aod=[x['date'] for x in dr]; _hkd=[x['date'] for x in _hk]
recs=json.load(open('recs28_state.json'))
have={(r['d'],r['p']) for r in recs}
newr=[]
for row in dr:
    if (row['date'],row['period']) in have: continue
    d=row['date']; j=_aod.index(d)
    i=bisect.bisect_right(_hkd,d)-1
    lo=bisect.bisect_left(_aod,_hkd[i]) if i>=0 else 0
    pos=min(j-lo+1,6)
    hs=_hk[i]['sp'] if i>=0 else _hk[0]['sp']
    pa=recs[-1]['a'] if recs else None
    newr.append(dict(d=d,p=row['period'],pos=pos,hs=hs,a=row['sp'],pa=pa,sg=SGIDX(row['sp'])))
newr.sort(key=lambda r:(r['d'],r['p']))
for r in newr: recs.append(r)
if newr:
    for i in range(1,len(recs)): recs[i]['pa']=recs[i-1]['a']
    recs[0]['pa']=recs[0].get('pa')
# 待开期
_d=(datetime.date.fromisoformat(dr[-1]['date'])+datetime.timedelta(days=1)).isoformat()
_lo=bisect.bisect_left(_aod,_hkd[-1])
_pos_next=min(len(dr)-_lo+1,6)
_pend=dict(d=_d,p=int(dr[-1]['period'])+1,pos=_pos_next,hs=int(_hk[-1]['sp']),pa=int(dr[-1]['sp']),sg=0,a=999)
recs=recs+[_pend]
print('recs',len(recs),'新增%d'%len(newr),'待开期 p%d pos%d hs%d pa%d'%(_pend['p'],_pend['pos'],_pend['hs'],_pend['pa']))
_DIM=os.environ.get('DIM','color')
def colorof(c):
    if _DIM=='parity': return c%2
    if _DIM=='size': return 0 if c<=24 else 1
    if c in {1, 2, 34, 35, 7, 8, 40, 12, 13, 45, 46, 18, 19, 23, 24, 29, 30}: return 0
    if c in {3, 4, 36, 37, 9, 10, 41, 42, 14, 15, 47, 48, 20, 25, 26, 31}: return 1
    return 2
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
_QT=int(os.environ.get('QT','4'));_QTM=int(os.environ.get('QTM','1'));_QLIM=3;_WP1=float(os.environ.get('WP1','1.00'));_WP2=0.00;_ZD=int(os.environ.get('ZD','7'));_ZDM=int(os.environ.get('ZDM','1'))
RCAP=int(os.environ.get('RCAP','38'));RCAP3=int(os.environ.get('RCAP3','0')) or RCAP
_RC=lambda p: (RCAP3 if p>=3 else RCAP)
_RSL=lambda p: (int(os.environ.get('RX3','0')) or RX) if p>=3 else RX
RX=int(os.environ.get('RX','2'));K=int(os.environ.get('KS','40'));FW=int(os.environ.get('FW','300'));BURN=300;BLK=int(os.environ.get('BLK','50'));WREP=float(os.environ.get('WREP','0.9'));W=(float(os.environ.get('W1','0.50')),float(os.environ.get('W2','0.25')),float(os.environ.get('W3','0.25')))
LAG=[(4,0.65),(3,0.325),(5,0.1625)]
WN2=float(os.environ.get('WN2','0.4'));WN2PM=float(os.environ.get('WNP','0.2'));WC0=float(os.environ.get('WC0','0.09'));WC3=float(os.environ.get('WC3','-0.09'));MW=int(os.environ.get('MW','10'));WN1=float(os.environ.get('WN1','0.2'));WN5=float(os.environ.get('WN5','0.2'))
BZ=float(os.environ.get('BZ','0.25'));BT=float(os.environ.get('BT','0.60'))
RZ1=float(os.environ.get('RZ1','0.25'));RT1=float(os.environ.get('RT1','1.60'))
RZ2=float(os.environ.get('RZ2','0.10'));RT2=float(os.environ.get('RT2','2.00'))
HD=float(os.environ.get('HD','0.0'))
H5=float(os.environ.get('H5','0.0'))
PB=float(os.environ.get('PB','0.0'))
PB2=float(os.environ.get('PB2','0.0'))
SEGMUL=float(os.environ.get('SEGMUL','1.0'))
PWB=float(os.environ.get('PWB','0.0'))
PJJ={1:[0,2,3,9],2:[0,1,7,9],3:[3,4,5,8],4:[0,2,6,8],5:[2,3,4,9],6:[0,4,6,7]}
_PX={4:[1,2,3,8],5:[2,4,7,8],6:[4,6,7,8]}
PAIRZ={'鼠':'马','马':'鼠','牛':'羊','羊':'牛','虎':'猴','猴':'虎','兔':'鸡','鸡':'兔','龙':'狗','狗':'龙','蛇':'猪','猪':'蛇'}
DUMPS=[]
out=[];cur_s=0;CA=CB=CC=F=Rr=L1=None
_cut=int(len(rows)*0.6)
import collections as _cl
def _mt(fn,mn=30):
    tab=_cl.defaultdict(_cl.Counter)
    for _r in rows[:_cut]: tab[fn(_r)][_r['sg']]+=1
    return {k:[s for s,_ in c.most_common()] for k,c in tab.items() if c.total()>=mn}

# ---- 港彩主表（TABHK=1）：用港彩自身序列建先验表，条件量同步换成港彩值 ----
_TABHK = os.environ.get('TABHK','0') == '1'
_hk_s = sorted(_hk, key=lambda r: (r['date'], int(r['period'])))
_hk_sp = {r['date']: int(r['sp']) for r in _hk_s}
_hk_nums = {r['date']: [int(x) for x in r['nums']] for r in _hk_s}
_aodates = sorted(set(rr['d'] for rr in recs))
def _prev_hk(date):
    i = bisect.bisect_right([r['date'] for r in _hk_s], date) - 1
    return int(_hk_s[i-1]['sp']) if i >= 1 else 0
def _ao_pos(date):
    j = bisect.bisect_left(_aodates, date)
    return min(j + 1, 6)
_rowsHK = []
for _r in _hk_s:
    _sp = int(_r['sp'])
    _rowsHK.append({'d': _r['date'], 'hs': _sp, 'pa': _prev_hk(_r['date']) if _r['date'] != _hk_s[0]['date'] else 0,
                    'sg': seg_of2(_sp), 'a': _sp, 'pos': _ao_pos(_r['date'])})
rows_tab = _rowsHK if _TABHK else rows

_DUMMY_DEF = 0
def _bk(frac, src=None):
    import collections as _c2
    _src = rows if src is None else src
    n=max(1,int(len(_src)*frac))
    tZ=_c2.defaultdict(_c2.Counter);tHK=_c2.defaultdict(_c2.Counter);tH=_c2.defaultdict(_c2.Counter)
    tZ2=_c2.defaultdict(_c2.Counter);tPZ=_c2.defaultdict(_c2.Counter);tPH=_c2.defaultdict(_c2.Counter)
    for _r in _src[:n]:
        _ps=_r['pa']; _pseg=seg_of2(_ps) if _ps else 9
        tZ[(zhi(_ps,_r['d']) if _ps else '-',_r['pos'])][_r['sg']]+=1
        tHK[_r['hs']][_r['sg']]+=1
        tH[_r['hs']//10][_r['sg']]+=1
        tZ2[(_r['hs']//10,_r['pos'])][_r['sg']]+=1
        tPZ[(_pseg,_r['pos'])][_r['sg']]+=1
        tPH[(_pseg,_r['hs']//10)][_r['sg']]+=1
    tQ1=_c2.defaultdict(_c2.Counter);tQ2=_c2.defaultdict(_c2.Counter);tQ3=_c2.defaultdict(_c2.Counter);tQ4=_c2.defaultdict(_c2.Counter)
    zD1=_c2.defaultdict(_c2.Counter);zD2=_c2.defaultdict(_c2.Counter);zD3=_c2.defaultdict(_c2.Counter);zD4=_c2.defaultdict(_c2.Counter)
    for _r in _src[:n]:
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
_a,_b,_h,_a4,_a5,_a6,_q1,_q2,_q3,_q4,_d1,_d2,_d3,_d4=_bk(0.6, rows_tab)


TOPS={'Z':_a,'HK':_b}
HKH=_h; TZ2=_a4; TPZ=_a5; TPH=_a6; TQ1=_q1; TQ2=_q2; TQ3=_q3; TQ4=_q4; ZD1=_d1; ZD2=_d2; ZD3=_d3; ZD4=_d4
for i,r in enumerate(recs):
    if _TABHK:
        r = dict(r); r['pa'] = _prev_hk(r['d'])
    if i>=BURN and (i-BURN)%BLK==0:
        _t1,_t2,_t3,_t4,_t5,_t6,_q1,_q2,_q3,_q4,_d1,_d2,_d3,_d4=_bk((i+BURN)/max(1,len(rows_tab)), rows_tab); TOPS={'Z':_t1,'HK':_t2}; HKH=_t3; TZ2=_t4; TPZ=_t5; TPH=_t6; TQ1=_q1; TQ2=_q2; TQ3=_q3; TQ4=_q4; ZD1=_d1; ZD2=_d2; ZD3=_d3; ZD4=_d4; ZD1=_d1; ZD2=_d2; ZD3=_d3; ZD4=_d4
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
        if pos==1 and os.environ.get('W1A'):
            _w=(float(os.environ['W1A']),float(os.environ.get('W2A','0.25')),float(os.environ.get('W3A','0.35')))
        elif pos==2 and os.environ.get('W1B'):
            _w=(float(os.environ['W1B']),float(os.environ.get('W2B','0.25')),float(os.environ.get('W3B','0.35')))
        else:
            _w=(float(os.environ.get('WP3','0.65')),float(os.environ.get('WP2','0.25')),float(os.environ.get('WP4','0.1'))) if pos>=3 else (W[0],W[1],W[2])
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
        v+=SEGMUL*1.2*(1.0-(_zl.index(_sg2) if _sg2 in _zl else 10)/10.0)
        v+=SEGMUL*0.5*(1.0-(_hkl.index(_sg2) if _sg2 in _hkl else 12)/12.0)
        v+=SEGMUL*2.6*(1.0-(_txl.index(_sg2) if _sg2 in _txl else 12)/12.0)
        v+=SEGMUL*0.6*(1.0-(_z2.index(_sg2) if _sg2 in _z2 else 10)/10.0)
        v+=SEGMUL*1.2*(1.0-(_zp.index(_sg2) if _sg2 in _zp else 10)/10.0)
        if _tops_tails and (c%10) in _tops_tails: v+=0.20*(1.0-(_tops_tails.index(c%10))/4.0)
        return -v
    _qv={}
    for _lq in (TQ1.get((r['hs']%10,pos),[]),TQ2.get(((r['pa']%10) if r['pa'] else 9,pos),[]),TQ3.get((g,pos),[]),TQ4.get(r['hs']%10,[])):
        for _iq,_tq in enumerate(_lq[:6]): _qv[_tq]=_qv.get(_tq,0.0)+1.0/(1+_iq)
    _tops_tails=sorted(_qv,key=lambda t:-_qv[t])[:_QT]
    _zv={}
    for _lz in (ZD1.get((zhi(r['pa'],r['d']) if r['pa'] else '-',pos),[]),ZD2.get((g,pos),[]),ZD3.get((zhi(r['pa'],r['d']) if r['pa'] else '-',r['hs']%10),[]),ZD4.get((zhi(r['pa'],r['d']) if r['pa'] else '-',pos//3),[])):
        for _iz,_zz in enumerate(_lz[:6]): _zv[_zz]=_zv.get(_zz,0.0)+1.0/(1+_iz)
    if _WP1>0: _zv[PAIRZ[zhi(r['hs'],r['d'])]]=_zv.get(PAIRZ[zhi(r['hs'],r['d'])],0.0)+_WP1
    if _WP2>0 and r['pa']: _zv[PAIRZ[zhi(r['pa'],r['d'])]]=_zv.get(PAIRZ[zhi(r['pa'],r['d'])],0.0)+_WP2
    _zodis=sorted(_zv,key=lambda z:-_zv[z])[:_ZD]
    orderd=sorted(allc,key=sc)
    if _ZDM>=1:
        _zc=[c for c in orderd if zhi(c,r['d']) in _zodis]
        if len(_zc)>=6: orderd=_zc+[c for c in orderd if zhi(c,r['d']) not in _zodis]
    if _QTM==1 and pos<=4:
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
    _n=31
    if pos==2: _n=28
    elif pos==3: _n=22
    elif pos==4: _n=23
    elif pos==5: _n=21
    elif pos==6: _n=17
    _nsf=float(os.environ.get('NS','0.85'))
    _wn=os.environ.get('WNSALL','')
    if _wn:
        _nsf*=float(_wn.split(',')[datetime.date.fromisoformat(r['d']).weekday()])
    elif datetime.date.fromisoformat(r['d']).weekday()==2: _nsf*=float(os.environ.get('WNS2','1.0'))
    _n=int(_n*_nsf)+int(os.environ.get('NA','0'))
    cd=list(orderd[:_n])
    _ni=sum(1 for _c in cd if (_c%10) in _tops_tails)
    _ne=int(os.environ.get('NE1','8')) if _ni<int(os.environ.get('NETH','13')) else int(os.environ.get('NE2','5'))
    _ex=[c for c in sorted(range(1,50),key=lambda c: sc(c)-0.60*(1.0-(_zl2.index(seg_of2(c)) if seg_of2(c) in _zl2 else 10)/10.0)-1.00*(1.0 if (c%10) in _tops_tails else 0.0)) if c not in cd][:_ne]
    cd=sorted(set(cd)|set(_ex))
    if (cur_s>=1 or os.environ.get('RSKIPALL','0')=='1') and not int(os.environ.get('RSKIP','0')):
        _p=set(cd)
        _v={}
        _VL=int(os.environ.get('VL','10')); _VT=int(os.environ.get('VT','5')); _VE=float(os.environ.get('VE','1.0')); _VW=(float(os.environ.get('VWZ','1')),float(os.environ.get('VWH','1')),float(os.environ.get('VWK','1')))
        for _wq,_lst in zip(_VW,(TOPS['Z'].get((zhi(r['pa'],r['d']) if r['pa'] else '-',r['pos']),[])[:(10+cur_s)], HKH.get(r['hs']//10,[])[:_VL], TOPS['HK'].get(r['hs'],[])[:_VL])):
            for _i,_s in enumerate(_lst[:_VT]):
                _v[_s]=_v.get(_s,0.0)+_wq*(1.0/((1+_i)**_VE))
        _ord=sorted(_v.items(),key=lambda x:-x[1])
        _full=None
        for _s,_sc2 in _ord:
            if _s in sel: continue
            _seg=set(range(SEG[_s][0],SEG[_s][1]+1))
            if not (_seg & _p):
                if len(_p|_seg)<=_RC(r['pos']): _p|=_seg
                elif _full is None: _full=_seg
        if _full and len(_p)<_RC(r['pos'])+_RSL(r['pos']):
            for _c in sorted([c for c in _full if c not in _p],key=sc)[:_RSL(r['pos'])]:
                _p.add(_c)
        cd=sorted(_p)
    if os.environ.get('DUMP'):
        _ordidx={c:i for i,c in enumerate(orderd)}
        _pool=set(cd)
        for c in range(1,50):
            DUMPS.append(dict(p=r['p'],d=r['d'],pos=r['pos'],cs=cur_s,c=c,sc=round(sc(c),5),
                              tail=int((c%10) in _tops_tails),zod=int(zhi(c,r['d']) in _zodis),
                              seg=seg_of2(c),rk=_ordidx.get(c,99),pool=int(c in _pool),hit=int(c==r['a']),
                              tq=(_tops_tails.index(c%10) if (c%10) in _tops_tails else 9),
                              zq=(_zodis.index(zhi(c,r['d'])) if zhi(c,r['d']) in _zodis else 9),
                              qv=round(_qv.get(c%10,0.0),3),
                              d0=min(abs(c-r['pa']),49-abs(c-r['pa'])) if r['pa'] else 25,
                              dh=min(abs(c-r['hs']),49-abs(c-r['hs'])),
                              last=int(c==r['pa']),
                              pn=int(c in (dr[i-1].get('nums') or [])),
                              hkn=int(c in (set(_hk[bisect.bisect_right(_hkd,r['d'])-1]['nums']) if _hk else set()))))
    _kill=os.environ.get('KILL','')
    if _kill:
        _kz=set()
        if 's' in _kill: _kz.add(PAIRZ.get(zhi(r['hs'],r['d'])))
        if 'p' in _kill and r['pa']: _kz.add(PAIRZ.get(zhi(r['pa'],r['d'])))
        cd=[c for c in cd if zhi(c,r['d']) not in _kz]
    _prevcd=set(out[-1][2]) if out else set()
    _pna=int(os.environ.get('PNA','0'))
    if _pna:
        _pv=dr[i-1].get('nums') or []
        _addc=[c for c in sorted(_pv,key=sc) if c not in set(cd)][:_pna]
        if _addc: cd=sorted(set(cd)|set(_addc))
    _hpa=int(os.environ.get('HPA','0'))
    if _hpa:
        _hn=[int(x) for x in (_hk_nums.get(r['d']) or [])]
        _addh=[c for c in sorted(_hn,key=sc) if c not in set(cd)][:_hpa]
        if _addh: cd=sorted(set(cd)|set(_addh))
    _ppna=int(os.environ.get('PPNA','0'))
    if _ppna and i>=2:
        _pv2=(dr[i-2].get('nums') or [])
        _adda=[c for c in sorted(_pv2,key=sc) if c not in set(cd)][:_ppna]
        if _adda: cd=sorted(set(cd)|set(_adda))
    _wcl=float(os.environ.get('WCL','0')); _ctop=int(os.environ.get('CTOP','0')); _cw=int(os.environ.get('CWIN','300'))
    _hc=set()
    if _wcl and _ctop:
        _cc=[0,0,0]
        for _rr in recs[max(0,i-_cw):i]: _cc[colorof(_rr['a'])]+=1
        _hc=set(sorted(range(3),key=lambda t:-_cc[t])[:_ctop])
    _pnp=int(os.environ.get('PNP','0'))
    if _pnp and _prevcd:
        cd=sorted(set(cd)|set(_prevcd))
    _dl=float(os.environ.get('DIVL','0')); _dz=float(os.environ.get('DIVZ','0'))
    if _dl or _dz:
        _n24=int(os.environ.get('CAP','24')); _pool=list(cd); _got=[]
        while len(_got)<_n24 and _pool:
            _best=None; _bs=1e9
            _core=int(os.environ.get('DIVC','0'))
            for _c in _pool:
                if _core and len(_got) < _core:
                    _pen=0.0
                else:
                    _pen=_dl*sum(1 for x in _got if x%10==_c%10)+_dz*sum(1 for x in _got if zhi(x,r['d'])==zhi(_c,r['d']))
                _v=sc(_c)+_pen
                if _v<_bs: _bs=_v; _best=_c
            _got.append(_best); _pool.remove(_best)
        cd=sorted(_got)
    _twin=int(os.environ.get('TAILR','0'))
    if _twin:
        _cnt=[0]*10
        for _rr in recs[max(0,i-_twin):i]:
            _cnt[_rr['a']%10]+=1
        _sg_=int(os.environ.get('TAILSGN','1'))
        _kp_=int(os.environ.get('TAILKEEP','6'))
        _order=sorted(range(10),key=lambda t:-_sg_*_cnt[t])[:_kp_]
        _keep=[c for c in cd if c%10 in set(_order)]
        _drop=[c for c in cd if c%10 not in set(_order)]
        if len(_keep)>24: _keep=sorted(_keep,key=sc)[:24]
        elif len(_keep)<24: _keep=_keep+sorted(_drop,key=sc)[:24-len(_keep)]
        cd=sorted(_keep)
    _tk=int(os.environ.get('TAILK','0'))
    if _tk:
        _tq2={}
        for t in range(10):
            _tc=[c for c in cd if c%10==t]
            _tq2[t]=(sum(-sc(c) for c in _tc)/max(1,len(_tc)), len(_tc))
        _bad=[t for t in sorted(_tq2,key=lambda t:(_tq2[t][0],-_tq2[t][1]))][:_tk]
        _keep=[c for c in cd if c%10 not in set(_bad)]
        _drop=[c for c in cd if c%10 in set(_bad)]
        if len(_keep)>24: _keep=sorted(_keep,key=sc)[:24]
        elif len(_keep)<24: _keep=_keep+sorted(_drop,key=sc)[:24-len(_keep)]
        cd=sorted(_keep)
    _cap=int(os.environ.get('CAP','28'))
    if True:
        if cur_s>=2: cd=sorted(sorted(cd,key=lambda c: sc(c)-HD*(1.0 if min(abs(c-r['hs']),49-abs(c-r['hs']))<=2 else 0)+PB*(1.0 if zhi(c,r['d'])==PAIRZ.get(zhi(r['hs'],r['d'])) else 0)+PB2*(1.0 if (r['pa'] and zhi(c,r['d'])==PAIRZ.get(zhi(r['pa'],r['d']))) else 0)+H5*(1.0 if (r['pa'] and min(abs(c-r['pa']),49-abs(c-r['pa']))<=5) else 0)+PWB*(1.0 if c in _prevcd else 0)-RZ2*(1.0 if zhi(c,r['d']) in _zodis else 0)-RT2*(1.0 if (c%10) in _tops_tails else 0.0)-_wcl*(1.0 if colorof(c) in _hc else 0))[:_cap])
        elif cur_s>=1: cd=sorted(sorted(cd,key=lambda c: sc(c)-HD*(1.0 if min(abs(c-r['hs']),49-abs(c-r['hs']))<=2 else 0)+PB*(1.0 if zhi(c,r['d'])==PAIRZ.get(zhi(r['hs'],r['d'])) else 0)+PB2*(1.0 if (r['pa'] and zhi(c,r['d'])==PAIRZ.get(zhi(r['pa'],r['d']))) else 0)+H5*(1.0 if (r['pa'] and min(abs(c-r['pa']),49-abs(c-r['pa']))<=5) else 0)+PWB*(1.0 if c in _prevcd else 0)-RZ1*(1.0 if zhi(c,r['d']) in _zodis else 0)-RT1*(1.0 if (c%10) in _tops_tails else 0.0)-_wcl*(1.0 if colorof(c) in _hc else 0))[:_cap])
        elif len(cd)>int(os.environ.get('TRIM','999')): cd=sorted(sorted(cd,key=lambda c: sc(c)-HD*(1.0 if min(abs(c-r['hs']),49-abs(c-r['hs']))<=2 else 0)+PB*(1.0 if zhi(c,r['d'])==PAIRZ.get(zhi(r['hs'],r['d'])) else 0)+PB2*(1.0 if (r['pa'] and zhi(c,r['d'])==PAIRZ.get(zhi(r['pa'],r['d']))) else 0)+H5*(1.0 if (r['pa'] and min(abs(c-r['pa']),49-abs(c-r['pa']))<=5) else 0)+PWB*(1.0 if c in _prevcd else 0)-BZ*(1.0 if zhi(c,r['d']) in _zodis else 0)-BT*(1.0 if (c%10) in _tops_tails else 0.0)-_wcl*(1.0 if colorof(c) in _hc else 0))[:_cap])
    _wq=int(os.environ.get('WQSEG','0')); _wqonly=int(os.environ.get('WQONLYWED','1'))
    if _wq:
        _wd=datetime.date.fromisoformat(r['d']).weekday()
        if (not _wqonly) or _wd==2:
            _sel=set()
            for _s in range(10):
                _sc2=[c for c in cd if seg_of2(c)==_s]
                if _sc2: _sel|=set(sorted(_sc2,key=sc)[:_wq])
            _rest=[c for c in cd if c not in _sel]
            _fill=max(0,int(os.environ.get('CAP','24'))-len(_sel))
            _sel|=set(sorted(_rest,key=sc)[:_fill])
            cd=sorted(_sel)
    _sk=int(os.environ.get('SEGK','0'))
    if _sk:
        _sc3={}
        for _s in range(10):
            _cc=[c for c in cd if seg_of2(c)==_s]
            _sc3[_s]=(sum(-sc(c) for c in _cc)/max(1,len(_cc)))
        _good=sorted(_sc3,key=lambda s:_sc3[s])[:10-_sk]
        _keep=[c for c in cd if seg_of2(c) in set(_good)]
        _drop=[c for c in cd if seg_of2(c) not in set(_good)]
        _n24=int(os.environ.get('CAP','24'))
        if len(_keep)>_n24: _keep=sorted(_keep,key=sc)[:_n24]
        elif len(_keep)<_n24: _keep=_keep+sorted(_drop,key=sc)[:_n24-len(_keep)]
        cd=sorted(_keep)
    _padn=int(os.environ.get('PADN','0'))
    if _padn and len(cd)<_padn:
        _rest2=[c for c in range(1,50) if c not in set(cd)]
        cd=sorted(set(cd)|set(sorted(_rest2,key=sc)[:_padn-len(cd)]))
    hh=r['a'] in cd
    _prevcd=set(cd)
    out.append((r,sel,cd,hh,cur_s));cur_s=0 if hh else cur_s+1

hist=out[:-1]; pend=out[-1]
CNY={2020:'2020-01-25',2021:'2021-02-12',2022:'2022-02-01',2023:'2023-01-22',2024:'2024-02-10',2025:'2025-01-29',2026:'2026-02-17',2027:'2027-02-06'}
def yk(d):
    y=int(d[:4]); c=CNY.get(y)
    return y-1 if (c and d<c) else y
H=[[yk(r['d']),r['p'],r['a'],' '.join('%02d'%c for c in cd)] for r,sel,cd,h,cs in hist]
nh=sum(1 for x in hist if x[3]); nc=sum(len(x[2]) for x in hist)
now=datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
h26=sum(1 for r,sel,cd,h,cs in hist if r['d']>='2026-01-01' and h); n26=sum(1 for r,sel,cd,h,cs in hist if r['d']>='2026-01-01')
meta=dict(asof=now,asofday=_d,n=len(hist),hit=nh,rate=round(100.0*nh/len(hist),2),avg=round(nc/len(hist),2),
          n26=n26,hit26=h26,rate26=round(100.0*h26/n26,2),
          pend_p=_pend['p'],pend_pos=_pend['pos'],pend_hs=_pend['hs'],pend_pa=_pend['pa'],added=len(newr))
json.dump(dict(hist=H,next={'%d'%_pend['p']:' '.join('%02d'%c for c in pend[2])},meta=meta),
          open(os.environ.get('OUT','m28_auto.json'),'w'),ensure_ascii=False)
json.dump(recs[:-1],open(os.environ.get('STATE_OUT','recs28_state.json'),'w'),ensure_ascii=False)
if os.environ.get('DUMP'): json.dump(DUMPS,open(os.environ['DUMP'],'w'))
print('历史 %d 期 命中 %d %.2f%% 均码 %.2f'%(len(hist),nh,100.0*nh/len(hist),nc/len(hist)))
print('待开期 %d pos%d %d码: %s'%(_pend['p'],_pend['pos'],len(pend[2]),' '.join('%02d'%c for c in pend[2])))
print('近5期:' if False else '')
for r,sel,cd,h,cs in hist[-5:]: print('  %s p%d pos%d 特%d %d码 %s'%(r['d'],r['p'],r['pos'],r['a'],len(cd),' '.join('%02d'%c for c in sorted(cd))))
json.dump([{'d':r['d'],'p':r['p'],'pos':r['pos'],'hs':r['hs'],'a':r['a'],'cd':sorted(cd),'hit':h,'rs':(cs>=1)} for r,sel,cd,h,cs in hist],open(os.environ.get('ROLL_OUT','roll28_auto.json'),'w'),ensure_ascii=False)
