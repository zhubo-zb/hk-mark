import json
from bisect import bisect_left
from collections import defaultdict,Counter
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
SEG=[(1,5),(6,9),(10,14),(15,19),(20,24),(25,29),(30,34),(35,39),(40,44),(45,49)]
def si(c):
    for i,(s,e) in enumerate(SEG):
        if s<=c<=e: return i
    return 9
CNY={'2020':'2020-01-25','2021':'2021-02-12','2022':'2022-02-01','2023':'2023-01-22','2024':'2024-02-10','2025':'2025-01-29','2026':'2026-02-17','2027':'2027-02-06'}
ZY={'2020':'鼠','2021':'牛','2022':'虎','2023':'兔','2024':'龙','2025':'蛇','2026':'马','2027':'羊'}
ZX=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
def zhi(c,d):
    y=str(int(d[:4]))
    if not (y in CNY and d>=CNY[y]): y=str(int(y)-1)
    base=ZX.index(ZY.get(y,'马'))
    return ZX[(base-(c-1)%12)%12]
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]
    for j in range(lo,hi):
        r=ao[j]; rows.append(dict(d=r['date'],a=r['sp'],pos=min(j-lo+1,6),hs=h['sp'],sg=si(r['sp']),hnums=h['nums']))
for k,r in enumerate(rows): r['pa']=rows[k-1]['a'] if k>=1 else None
N=len(rows);cut=int(N*.6);tr=rows[:cut]
PJ={1:[0,2,3,9],2:[0,1,7,9],3:[0,4,5,7],4:[1,2,3,8],5:[2,3,4,9],6:[0,4,6,7]}
R={0:[12.4,7.6,9.3,12.8,11.7,7.2,8.6,11.4,9.0,10.0],1:[11.8,10.0,10.0,10.7,10.9,9.7,10.9,10.4,6.2,9.5],
   2:[10.2,9.1,9.9,8.8,10.6,9.1,10.9,12.0,6.9,12.4],3:[9.5,11.4,10.0,7.3,6.8,9.5,9.1,11.8,11.8,12.7],
   4:[13.3,11.4,9.2,8.1,7.4,8.1,9.6,10.7,10.3,11.8]}
POSPOOL={1:[1,9,7,6],2:[0,1,7,9],3:[0,4,1,5],4:[3,2,0,6],5:[2,8,9,3],6:[7,4,0,6]}
CELLN=Counter((r['hs']//10,r['pos']) for r in tr)
CR={p:{c:sum(1 for r in tr if r['pos']==p and r['a']==c)/max(sum(1 for r in tr if r['pos']==p),1) for c in range(1,50)} for p in range(1,7)}
def cd(sel): return sorted(sum([list(range(SEG[i][0],SEG[i][1]+1)) for i in sel],[]))
def base(r):
    gh,gw=r['hs']//10,r['hs']%10
    if r['pos']<=3 and gh>=3 and gw<=4: return set(range(1,10))|set(range(40,50))
    if r['pos']>=5: return set(cd(POSPOOL[r['pos']]))
    if CELLN[(gh,r['pos'])]>=20:
        b=list(PJ[r['pos']]); low=min(b,key=lambda i:R[gh][i]); t=max(range(10),key=lambda i:R[gh][i])
        return set(cd(b if t in b else [t if i==low else i for i in b]))
    return set(cd(POSPOOL[r['pos']]))
def ranked(r): return sorted(base(r),key=lambda c:-CR[r['pos']][c])
SIG={'_ZHI_POS':lambda r:(zhi(r['pa'],r['d']) if r['pa'] else '-',r['pos']),'HKSP':lambda r:r['hs'],
     'HKTX':lambda r:(r['hs']//10,r['hs']%10)}
TOPS={}
for n,f in SIG.items():
    tab=defaultdict(Counter)
    for r in tr: tab[f(r)][r['sg']]+=1
    TOPS[n]={v:[s for s,_ in c.most_common()] if c.total()>=30 else [] for v,c in tab.items()}
def build(r,n13,sigs):
    p=set(ranked(r)[:n13])
    for n,K in sigs:
        for s in TOPS[n].get(SIG[n](r),[])[:K]:
            seg=set(range(SEG[s][0],SEG[s][1]+1))
            if not (seg&p): p|=seg
    return sorted(p)
def run(label,fn):
    seq=[]
    streak=0
    for r in rows:
        p=fn(r,streak)
        hit=r['a'] in p; seq.append((hit,len(p),r))
        streak=streak+1 if not hit else 0
    n=len(seq);h=sum(1 for s in seq if s[0]);cost=sum(s[1] for s in seq)
    m=defaultdict(lambda:[0,0])
    for s in seq:
        k=s[2]['d'][:7];m[k][1]+=s[1]
        if s[0]: m[k][0]+=1
    nets=[v[0]*47-v[1] for v in m.values()]
    def st(ss):
        mx=0;cur=0;c6=0
        for s in ss:
            if not s[0]: cur+=1;mx=max(mx,cur)
            else:
                if cur>=6: c6+=1
                cur=0
        if cur>=6: c6+=1
        return mx,c6
    mx,c6=st(seq); t=seq[:cut];v=seq[cut:]; mxv,c6v=st(v)
    def ev(ss):
        hh=sum(1 for s in ss if s[0]);cc=sum(s[1] for s in ss);return (hh*47-cc)/len(ss)
    print('%-32s 均码%.2f 命中%.2f%% 月净%+.0f 连错%2d 连错≥6:%2d | 训练%+.2f 验证%+.2f 验证连错%2d'%(
        label,cost/n,100.0*h/n,sum(nets)/len(nets),mx,c6,ev(t),ev(v),mxv))
def f(r,streak):
    if streak>=2: return build(r,13,[('_ZHI_POS',2)])
    return sorted(ranked(r)[:13])
run('13码平注',lambda r,s:sorted(ranked(r)[:13]))
for combo in ([('_ZHI_POS',2),('HKSP',1)],[('_ZHI_POS',2),('HKTX',2)],[('_ZHI_POS',3),('HKSP',2)]):
    lab='连错2期+'+'+'.join('%s%d'%(n.replace('_',''),K) for n,K in combo)
    run(lab,lambda r,s,c=combo: build(r,13,c) if s>=2 else sorted(ranked(r)[:13]))
