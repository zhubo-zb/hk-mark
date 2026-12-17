import json
from bisect import bisect_left
from collections import defaultdict,Counter
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]; sp=[r['sp'] for r in ao]
SEG=[(1,5),(6,9),(10,14),(15,19),(20,24),(25,29),(30,34),(35,39),(40,44),(45,49)]
PJ={1:[0,2,3,9],2:[0,1,7,9],3:[0,4,5,7],4:[1,2,3,8],5:[2,3,4,9],6:[0,4,6,7]}
R={0:[12.4,7.6,9.3,12.8,11.7,7.2,8.6,11.4,9.0,10.0],1:[11.8,10.0,10.0,10.7,10.9,9.7,10.9,10.4,6.2,9.5],
   2:[10.2,9.1,9.9,8.8,10.6,9.1,10.9,12.0,6.9,12.4],3:[9.5,11.4,10.0,7.3,6.8,9.5,9.1,11.8,11.8,12.7],
   4:[13.3,11.4,9.2,8.1,7.4,8.1,9.6,10.7,10.3,11.8]}
POSPOOL={1:[1,9,7,6],2:[0,1,7,9],3:[0,4,1,5],4:[3,2,0,6],5:[2,8,9,3],6:[7,4,0,6]}
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]['sp']
    for j in range(lo,hi):
        rows.append(dict(d=ao[j]['date'],a=sp[j],gh=h//10,gw=h%10,pos=min(j-lo+1,6)))
N=len(rows); cut=int(N*.6); tr=rows[:cut]
CELLN=Counter((r['gh'],r['pos']) for r in tr)
CR={p:{c:sum(1 for r in tr if r['pos']==p and r['a']==c)/max(sum(1 for r in tr if r['pos']==p),1) for c in range(1,50)} for p in range(1,7)}
def cd(sel): return sorted(sum([list(range(SEG[i][0],SEG[i][1]+1)) for i in sel],[]))
def base(r):
    if r['pos']<=3 and r['gh']>=3 and r['gw']<=4: return set(range(1,10))|set(range(40,50))
    if r['pos']>=5: return set(cd(POSPOOL[r['pos']]))
    if CELLN[(r['gh'],r['pos'])]>=20:
        b=list(PJ[r['pos']]); low=min(b,key=lambda i:R[r['gh']][i]); t=max(range(10),key=lambda i:R[r['gh']][i])
        return set(cd(b if t in b else [t if i==low else i for i in b]))
    return set(cd(POSPOOL[r['pos']]))
seq=[]
for r in rows:
    pool=sorted(sorted(base(r),key=lambda c:-CR[r['pos']][c])[:13])
    seq.append((r['a'] in pool,len(pool),r['d']))
# 各注码策略：返回每期注码系数 mult
def run(label,mult_fn):
    M=1000.0; peak=M; mdd=0; net=0.0
    m=defaultdict(lambda:[0,0,0.0])
    loss=0
    for i,(hit,k,d) in enumerate(seq):
        mult=mult_fn(i)
        stake=13.0*mult
        gross=47.0*mult if hit else 0.0   # 只赔命中那 1 码：47 * mult
        pnl=gross-stake
        net+=pnl; M+=pnl
        kk=d[:7]; m[kk][1]+=1; m[kk][2]+=stake
        if hit: m[kk][0]+=mult
        peak=max(peak,M); mdd=max(mdd,(peak-M)/peak)
    print('%-30s 月净%+7.1f 终值%8.1f 回撤%5.1f%% 净%+8.1f'%(label,
        sum((v[0]*47-v[2])/1 for v in m.values())/len(m), M,100*mdd,net))
def mk_consec(n,ratio):
    def f(i):
        l=0
        for j in range(i-1,-1,-1):
            if not seq[j][0]: l+=1
            else: break
        return ratio if l>=n else 1.0
    return f
def mk_recent(win,thr,ratio):
    def f(i):
        w=seq[max(0,i-win):i]
        if len(w)<win: return 1.0
        hr=sum(1 for s in w if s[0])/len(w)
        return ratio if hr<thr else 1.0
    return f
run('平注',lambda i:1.0)
run('连错2期后降半注',mk_consec(2,0.5))
run('连错1期后降半注',mk_consec(1,0.5))
run('连错3期后降半注',mk_consec(3,0.5))
run('近5期命中<30%降半注',mk_recent(5,0.30,0.5))
run('近5期命中<20%降半注',mk_recent(5,0.20,0.5))
run('连错2期后降到0.25',mk_consec(2,0.25))
