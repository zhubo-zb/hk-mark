import json
from collections import defaultdict
src=open('daily_pick.py').read().split('# ---------- 全量回测')[0]
src=src.replace("ao,na=upd('ao_draws.json','2'); hk,nh=upd('hk_draws.json','1')",
                "ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))")
ns={}; exec(src,ns)
rows=ns['rows']; SEG=ns['SEG']; ao=ns['ao']
N=len(rows); cut=int(N*.6)
def segof(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i
    return 9
ss=[segof(r['a']) for r in rows]
def gapv(k,s):
    g=0
    for j in range(k-1,-1,-1):
        if ss[j]==s: break
        g+=1
    return g
def bkt(g):
    return 0 if g==0 else 1 if g==1 else 2 if g==2 else 3 if g<=4 else 4 if g<=7 else 5
KEYS={
 'gap':      lambda k,s: ('g',bkt(gapv(k,s))),
 'dist':     lambda k,s: ('d',abs(s-ss[k-1]) if k else 9),
 'dir':      lambda k,s: ('r',(s-ss[k-1]+10)%10 if k else 9),
 'pat':      lambda k,s: ('p', (('3' if ss[k-3]==ss[k-1] else '')+('2' if len({ss[k-3],ss[k-2],ss[k-1]})==2 else '')+('1' if len({ss[k-3],ss[k-2],ss[k-1]})==3 else '')) if k>=3 else '-'),
 'sphead':   lambda k,s: ('sh',rows[k]['a']//10),
 'sptail':   lambda k,s: ('st',rows[k]['a']%10),
 'hkhead':   lambda k,s: ('hh',rows[k]['hs']//10),
 'hktail':   lambda k,s: ('ht',rows[k]['hs']%10),
 'mon':      lambda k,s: ('m',rows[k]['d'][5:7]),
 'pmaxh':    lambda k,s: ('x',max(n//10 for n in ao[k]['nums'])),
 'pminh':    lambda k,s: ('n',min(n//10 for n in ao[k]['nums'])),
 'pnh':      lambda k,s: ('u',len({n//10 for n in ao[k]['nums']})),
 'psum':     lambda k,s: ('s',sum(ao[k]['nums'])//25),
 'pspan':    lambda k,s: ('k',(max(ao[k]['nums'])-min(ao[k]['nums']))//10),
 'psumtail': lambda k,s: ('t',sum(ao[k]['nums'])%10),
 'gap2':     lambda k,s: ('g2',(bkt(gapv(k,s)),bkt(gapv(k,ss[k-1])) if k else 0)),
 'xgap':     lambda k,s: ('xg',(bkt(gapv(k,s)),rows[k]['hs']//10)),
 'xpmax':    lambda k,s: ('xn',(rows[k]['a']//10, max(n//10 for n in ao[k]['nums']))),
 'xhk':      lambda k,s: ('xh',(rows[k]['hs']%10, bkt(gapv(k,s)) if k else 0)),
}

CR=ns['CR']; SZ=[5,4,5,5,5,5,5,5,5,5]
def segw(c): return segof(c)
def quota(r,cap,K=13,top=None):
    pos=r['pos']; order=sorted(range(1,50),key=lambda c:-CR[pos][c])
    if top: order=[c for c in order if c in top]
    cnt={}; sel=[]
    # 一轮：按段配额取
    for c in order:
        s=segw(c)
        if cnt.get(s,0)>=cap: continue
        sel.append(c); cnt[s]=cnt.get(s,0)+1
        if len(sel)>=K: break
    if len(sel)<K:
        for c in order:
            if c in sel: continue
            sel.append(c)
            if len(sel)>=K: break
    return sorted(sel)
def out13(r):
    pool=sorted(ns['base13'](r))
    cd=sorted(pool,key=lambda c:-CR[r['pos']][c])[:11]
    outs=sorted([c for c in range(1,50) if c not in pool],key=lambda c:-CR[r['pos']][c])
    return sorted(cd+outs[:2])
def rescueN(r,cd,nz):
    p=set(cd)
    keys={'Z':(ns['zhi'](r['pa'],r['d']) if r['pa'] else '-',r['pos']),'HK':r['hs']}
    for kind,nk in (('Z',nz),('HK',2)):
        for sg in ns['TOPS'][kind].get(keys[kind],[])[:nk]:
            a,b=SEG[sg]; seg=set(range(a,b+1))
            if not (seg&p): p|=seg
    return sorted(p)
from collections import defaultdict as dd
def run(gen,T=2,fn=lambda s:3+s,lo=0,hi=None):
    hi=hi or N; streak=0; ok=0; amt=0; cur=0; mx=0; c6=0; hits=[]
    for k in range(lo,hi):
        r=rows[k]; cd=rescueN(r,ns['base13'](r),fn(streak)) if streak>=T else gen(r)
        h=r['a'] in cd; hits.append((h,len(cd))); ok+=h; amt+=len(cd)
        if not h: cur+=1; mx=max(mx,cur)
        else:
            if cur>=6: c6+=1
            cur=0
        streak=0 if h else streak+1
    if cur>=6: c6+=1
    m=dd(lambda:[0,0])
    for i,(h,c) in enumerate(hits):
        key=rows[lo+i]['d'][:7]; m[key][1]+=c; m[key][0]+=h
    nets=[v[0]*47-v[1] for v in m.values()]
    return 100*ok/(hi-lo),amt/(hi-lo),ok*47-amt,sum(nets)/len(nets),mx,c6
def outk(r,K,rule):
    pool=sorted(ns['base13'](r))
    main=sorted(pool,key=lambda c:-CR[r['pos']][c])[:K]
    need=13-K
    cand=[c for c in range(1,50) if c not in pool]
    if rule=='top':
        o=sorted(cand,key=lambda c:-CR[r['pos']][c])[:need]
    else:
        best={}
        for c in cand:
            s2=segof(c)
            if s2 not in best or CR[r['pos']][c]>CR[r['pos']][best[s2]]: best[s2]=c
        o=[best[s2] for s2 in sorted(best,key=lambda s2:-CR[r['pos']][best[s2]])[:need]]
    return sorted(main+o)
def cut49(r,K):
    return sorted(range(1,50),key=lambda c:-CR[r['pos']][c])[:K]
C={'现13(11+2)':out13,'12主1跨top':(lambda r:outk(r,12,'top'))}
for K in (8,9,10,11,12):
    C['全局剪%d'%K]=(lambda K: (lambda r: cut49(r,K)))(K)

from collections import Counter
def stat(lo,hi):
    sel=Counter(); hit=Counter(); st=0; segc=Counter(); segopen=Counter()
    for k in range(lo,hi):
        r=rows[k]
        cd=rescueN(r,ns['base13'](r),3+st) if st>=2 else out13(r)
        for c in cd: sel[c]+=1; segc[segof(c)]+=1
        if r['a'] in cd: hit[r['a']]+=1
        segopen[segof(r['a'])]+=1
        st=0 if r['a'] in cd else st+1
    return sel,hit,segc,segopen
s0,h0,c0,o0=stat(0,cut); s1,h1,c1,o1=stat(cut,N)
data=[]
for c in range(1,50):
    n0,m0,n1,m1=s0[c],h0[c],s1[c],h1[c]
    data.append(dict(c=c,seg=segof(c),n0=n0,m0=m0,n1=n1,m1=m1,
                     r0=(100*m0/n0 if n0 else None),r1=(100*m1/n1 if n1 else None),
                     n=n0+n1,m=m0+m1,r=(100*(m0+m1)/(n0+n1) if n0+n1 else None)))
json.dump(dict(codes=data,base=100/49,n=N,cut=cut,
   seg=[dict(i=i,n=sum(c0[i],c1[i]) if False else (c0[i]+c1[i]),open=o0[i]+o1[i],
             w=SEG[i][1]-SEG[i][0]+1) for i in range(10)],tone=None),
   open('code_stat.json','w'),ensure_ascii=False,default=int)
print('%-3s %-9s %5s %5s %7s %5s %5s %7s %6s'%('码','段','训练选','训练中','训练%','验证选','验证中','验证%','偏差'))
sel0=[d for d in data if d['n0']>=80]
cold=sorted(sel0,key=lambda d:d['r0'])[:6]
hot=sorted(sel0,key=lambda d:d['r0'])[-6:]
for d in cold+[None]+list(reversed(hot)):
    if d is None: print('---'); continue
    print('%2d  %-9s %4d %5d %6.2f%% %5d %5d %6s %+5.2f'%(d['c'],NM[d['seg'],0],d['n0'],d['m0'],d['r0'],d['n1'],d['m1'],
        ('%.2f%%'%d['r1']) if d['r1'] else '-',(d['r']-100/49) if d['r'] else 0))
