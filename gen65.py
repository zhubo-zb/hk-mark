import json
from bisect import bisect_left
from collections import Counter
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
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
    for j in range(lo,hi): rows.append(dict(d=ao[j]['date'],a=ao[j]['sp'],gh=h//10,gw=h%10,pos=min(j-lo+1,6)))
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
    p=base(r); p=set(sorted(p,key=lambda c:-CR[r['pos']][c])[:13])
    seq.append((r['a'] in p,len(p),r['d']))
n=len(seq); H=sum(1 for s in seq if s[0])/n; K=sum(s[1] for s in seq)/n
print('13码序列: 期数%d 命中%.2f%% 平均码%.2f'%(n,100*H,K))
b=47/K-1; q=1-H
print('每注净赔率 b=%.3f  凯利 f*=(bp-q)/b=%.2f%%（每期押总资金的这个比例）'%(b,100*(b*H-q)/b))
def sim(f,label):
    M=1000.0; peak=M; mdd=0; trough=M; bankrupt=False; mins=1e9
    for hit,k,d in seq:
        stake=M*f
        if hit: M += stake*(47/k)-stake
        else: M -= stake
        mins=min(mins,M)
        if M>peak: peak=M
        mdd=max(mdd,(peak-M)/peak)
    print('%-14s 终值%9.1f 倍数%6.2fx 最大回撤%5.1f%% 最低点%6.1f'%(label,M,M/1000,100*mdd,mins))
for f,lab in ((0.02,'每期押2%'),(0.035,'押3.5%(1/3凯利)'),(0.06,'押6%(半凯利)'),(0.118,'押11.8%(全凯利)'),(0.20,'押20%(2倍凯利)'),(0.35,'押35%(超凯利)')):
    sim(f,lab)
# 平注：每期固定押 13 注（资金不按比例）
M=1000.0;peak=M;mdd=0
for hit,k,d in seq:
    if hit: M+=47*(13.0/k)-13
    else: M-=13
    peak=max(peak,M); mdd=max(mdd,(peak-M)/peak)
print('%-14s 终值%9.1f 倍数%6.2fx 最大回撤%5.1f%%'%('每期固定13注',M,M/1000,100*mdd))
