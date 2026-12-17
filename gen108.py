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

SZ=[5,4,5,5,5,5,5,5,5,5]
def netgain(sig,lo,hi):
    gains=[];accs=[]
    for k in range(lo,hi):
        if not k: continue
        ss_=sig(k)
        if ss_ is None: continue
        s=ss_
        e=1-SZ[s]/49.0
        gains.append((1 if ss[k]!=s else 0)-e)
        accs.append(1 if ss[k]!=s else 0)
    n=len(gains)
    mean=sum(gains)/n; sd=(sum((g-mean)**2 for g in gains)/n)**.5
    return 100*sum(accs)/n,100*mean,100*sd/n**.5,n
# dist 信号（训练段算速率）
tab=defaultdict(lambda: defaultdict(int)); tot=defaultdict(int)
for k in range(cut):
    for s in range(10):
        d=abs(s-ss[k-1]) if k else 9
        tab[d][s]+=1; tot[d]+=1
def dist_sig(k):
    sc={s:tab[abs(s-ss[k-1])].get(s,0)/max(tot[abs(s-ss[k-1])],1) for s in range(10)}
    return min(sc,key=lambda x:sc[x])
def seg1(k): return 1
def seg0(k): return 0
for nm,f in (('dist最冷段',dist_sig),('死排06-09(段1)',seg1),('死排01-05(段0)',seg0)):
    a,g,se,n=netgain(f,cut,N)
    print('%-14s 验证%d期 排除准确率%.2f%% 校正后净增益%+.2f%% ±%.2f  %s'%(nm,n,a,g,1.96*se,'显著' if abs(g)>1.96*se else '不显著'))
