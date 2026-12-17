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

tab=defaultdict(lambda: defaultdict(int)); tot=defaultdict(int)
for k in range(cut):
    for s in range(10):
        d=abs(s-ss[k-1]) if k else 9
        tab[d][s]+=1; tot[d]+=1
print('距离  n     各段开出率(0..9)  ' )
for d in range(6):
    n=tot[d]
    if n<40: continue
    print(' %d  %5d  '%(d,n)+' '.join('%4.1f'%(100*tab[d].get(s,0)/n) for s in range(10)))
# 验证段
for name,lo,hi in (('训练',0,cut),('验证',cut,N)):
    ok1=ok2=0;c=0
    for k in range(lo,hi):
        if not k: continue
        sc={s:tab[abs(s-ss[k-1])].get(s,0)/max(tot[abs(s-ss[k-1])],1) for s in range(10)}
        o=sorted(sc,key=lambda x:sc[x])
        c+=1; ok1+= ss[k]!=o[0]; ok2+= ss[k] not in o[:2]
    print('%s 排除1段 %.2f%%(基线90)  排除2段 %.2f%%(基线80)'%(name,100*ok1/c,100*ok2/c))
# 逐年
for y in ['2021','2022','2023','2024','2025','2026']:
    ks=[k for k in range(cut,N) if rows[k]['d'][:4]==y]
    if len(ks)<50: continue
    ok1=0
    for k in ks:
        sc={s:tab[abs(s-ss[k-1])].get(s,0)/max(tot[abs(s-ss[k-1])],1) for s in range(10)}
        ok1+= ss[k]!=min(sc,key=lambda x:sc[x])
    print('  %s  %d期 排除1段 %.2f%%'%(y,len(ks),100*ok1/len(ks)))
