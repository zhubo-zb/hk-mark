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

# 码级遗漏：某码已连续 N 期未开，下期开出率
last={c:0 for c in range(1,50)}
def bkt_(g):
    return 0 if g==0 else 1 if g==1 else 2 if g==2 else 3 if g==3 else 4 if g==4 else 5 if g<=7 else 6 if g<=11 else 7 if g<=19 else 8 if g<=29 else 9
tab=defaultdict(lambda:[0,0])
res=[]
for k in range(N):
    a=rows[k]['a']
    for c in range(1,50):
        if c==a: continue
        g=k-last[c]
        b=bkt_(g)
        tab[b][1]+=1
        last[c]=k if False else last[c]
    for c in range(1,50):
        last[c]=k+1 if c==a else last[c]
    # 开出率统计放到下期
    res.append(k)
# 重新精确统计：用每期开始时的遗漏
last={c:-1 for c in range(1,50)}
tab=defaultdict(lambda:[0,0])
for k in range(N):
    a=rows[k]['a']
    for c in range(1,50):
        g=k-last[c]-1 if last[c]>=0 else 0
        b=bkt_(g)
        tab[b][1]+=1
        if c==a: tab[b][0]+=1
    last[a]=k
print('遗漏桶   样本      下期开出率   基线2.04%')
lab={0:'0期(连开)',1:'1期',2:'2期',3:'3期',4:'4期',5:'5-7期',6:'8-11期',7:'12-19期',8:'20-29期',9:'30期以上'}
for b in sorted(tab):
    h,n=tab[b]
    print('%-10s %7d   %5.2f%%   %+.2f'%(lab[b],n,100*h/n,100*h/n-100/49))
