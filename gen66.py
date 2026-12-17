import json
from bisect import bisect_left
from collections import defaultdict,Counter
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]['sp']
    for j in range(lo,hi): rows.append(dict(d=ao[j]['date'],a=ao[j]['sp'],gh=h//10,gw=h%10,pos=min(j-lo+1,6)))
N=len(rows); cut=int(N*.6); tr=rows[:cut]; va=rows[cut:]
# A. 无条件杀1头（剩39码）与杀1尾（剩44码）
hit39=sum(1 for r in rows if r['a']//10!=0)  # 杀0头
print('A 杀1头(剩39码): 命中%.2f%% 保本%.2f%% 每期%+.2f'%(100.0*hit39/N,100.0*39/47,(hit39*47-39*N)/N))
# B. 每格训练段最冷头 → 验证段该头命中率（杀中率）
print('\nB 按「港头+位置」格训练段最冷头，验证段该头开出的比例（杀中率=1-该值）')
tot=0;n_ok=0
for g in range(5):
    for p in range(1,7):
        rr=[r for r in tr if r['gh']==g and r['pos']==p]; nn=len(rr)
        vv=[r for r in va if r['gh']==g and r['pos']==p]
        if nn<40 or len(vv)<25: continue
        fr=[sum(1 for r in rr if r['a']//10==h)/nn for h in range(5)]
        cold=min(range(5),key=lambda h:fr[h])
        hv=sum(1 for r in vv if r['a']//10==cold)/len(vv)
        print('  港%d头 pos%d n=%d/%d 训练最冷头=%d(训练%.1f%%) 验证命中%.1f%% 杀中%.1f%% %s'%(
            g,p,nn,len(vv),cold,100*fr[cold],100*hv,100*(1-hv),'可用' if hv<0.17 else ''))
        tot+=1
# C. 13码剔掉被杀头
SEG=[(1,5),(6,9),(10,14),(15,19),(20,24),(25,29),(30,34),(35,39),(40,44),(45,49)]
PJ={1:[0,2,3,9],2:[0,1,7,9],3:[0,4,5,7],4:[1,2,3,8],5:[2,3,4,9],6:[0,4,6,7]}
R={0:[12.4,7.6,9.3,12.8,11.7,7.2,8.6,11.4,9.0,10.0],1:[11.8,10.0,10.0,10.7,10.9,9.7,10.9,10.4,6.2,9.5],
   2:[10.2,9.1,9.9,8.8,10.6,9.1,10.9,12.0,6.9,12.4],3:[9.5,11.4,10.0,7.3,6.8,9.5,9.1,11.8,11.8,12.7],
   4:[13.3,11.4,9.2,8.1,7.4,8.1,9.6,10.7,10.3,11.8]}
POSPOOL={1:[1,9,7,6],2:[0,1,7,9],3:[0,4,1,5],4:[3,2,0,6],5:[2,8,9,3],6:[7,4,0,6]}
CELLN=Counter((r['gh'],r['pos']) for r in tr)
CR={p:{c:sum(1 for r in tr if r['pos']==p and r['a']==c)/max(sum(1 for r in tr if r['pos']==p),1) for c in range(1,50)} for p in range(1,7)}
COLD={}
for g in range(5):
    for p in range(1,7):
        rr=[r for r in tr if r['gh']==g and r['pos']==p]
        if len(rr)<40: continue
        fr=[sum(1 for r in rr if r['a']//10==h)/len(rr) for h in range(5)]
        COLD[(g,p)]=min(range(5),key=lambda h:fr[h])
def cd(sel): return sorted(sum([list(range(SEG[i][0],SEG[i][1]+1)) for i in sel],[]))
def base(r):
    if r['pos']<=3 and r['gh']>=3 and r['gw']<=4: return set(range(1,10))|set(range(40,50))
    if r['pos']>=5: return set(cd(POSPOOL[r['pos']]))
    if CELLN[(r['gh'],r['pos'])]>=20:
        b=list(PJ[r['pos']]); low=min(b,key=lambda i:R[r['gh']][i]); t=max(range(10),key=lambda i:R[r['gh']][i])
        return set(cd(b if t in b else [t if i==low else i for i in b]))
    return set(cd(POSPOOL[r['pos']]))
def run(label,fn):
    seq=[]
    for r in rows:
        p13=set(sorted(base(r),key=lambda c:-CR[r['pos']][c])[:13]); p=fn(r,p13)
        seq.append((r['a'] in p,len(p),r))
    n=len(seq);h=sum(1 for s in seq if s[0]);cost=sum(s[1] for s in seq)
    m=defaultdict(lambda:[0,0,0])
    for s in seq:
        k=s[2]['d'][:7];m[k][1]+=1;m[k][2]+=s[1]
        if s[0]: m[k][0]+=1
    nets=[v[0]*47-v[2] for v in m.values()]
    t=seq[:cut];v=seq[cut:]
    def ev(ss):
        hh=sum(1 for s in ss if s[0]);cc=sum(s[1] for s in ss);return (hh*47-cc)/len(ss)
    print('%-24s 码%.2f 命中%.2f%% 每期%+.2f 月净%+.0f | 训练%+.2f 验证%+.2f'%(
        label,cost/n,100.0*h/n,(h*47-cost)/n,sum(nets)/len(nets),ev(t),ev(v)))
print('\nC 把「杀头」用在 13 码上：')
run('13码(原)',lambda r,p:p)
run('13码剔掉冷头码',lambda r,p:{c for c in p if c//10!=COLD.get((r['gh'],r['pos']),-1)})
