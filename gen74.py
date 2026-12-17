import json,math
from bisect import bisect_left
from collections import defaultdict,Counter
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
SEG=[(1,5),(6,9),(10,14),(15,19),(20,24),(25,29),(30,34),(35,39),(40,44),(45,49)]
def si(c):
    for i,(s,e) in enumerate(SEG):
        if s<=c<=e: return i
    return 9
# 构建每期行：window 内 pos1..6
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]
    for j in range(lo,hi):
        r=ao[j]
        rows.append(dict(i=len(rows),d=r['date'],p=r['period'],a=r['sp'],sg=si(r['sp']),
            hn=r['nums'],pos=min(j-lo+1,6),hd=h['date'],hs=h['sp'],hnums=h['nums'],hper=h['period']))
N=len(rows); cut=int(N*.6)
# 各期前值
for k,r in enumerate(rows):
    r['pa']=rows[k-1]['a'] if k>=1 else None
    r['psg']=rows[k-1]['sg'] if k>=1 else None
    r['pa2']=rows[k-2]['sg'] if k>=2 else None
    r['pa3']=rows[k-3]['sg'] if k>=3 else None
    r['a5']=[x['sg'] for x in rows[k-5:k]]
    r['a10']=[x['sg'] for x in rows[k-10:k]]
    # 连续同段长度
    L=0
    for j in range(k-1,-1,-1):
        if rows[j]['sg']==rows[k-1]['sg']: L+=1
        else: break
    r['run']=L
    # 上次开该段距今
    last={}
    for j in range(max(0,k-20),k):
        last.setdefault(rows[j]['sg'],k-j)
    r['gap']=last
signals={}
signals['hk_sp']=lambda r:r['hs']
signals['hk_头']=lambda r:r['hs']//10
signals['hk_尾']=lambda r:r['hs']%10
signals['hk_段']=lambda r:si(r['hs'])
signals['hk和尾']=lambda r:(sum(r['hnums'])%10)
signals['hk和段']=lambda r:(sum(r['hnums'])//5)%10
signals['hk最大段']=lambda r:si(max(r['hnums']))
signals['hk最小段']=lambda r:si(min(r['hnums']))
signals['上期段']=lambda r:r['psg']
signals['上期头']=lambda r:(r['pa']//10)
signals['上期尾']=lambda r:(r['pa']%10)
signals['上2段']=lambda r:r['pa2']
signals['上3段']=lambda r:r['pa3']
signals['上2段*10+上1段']=lambda r:(r['pa2'],r['psg'])
signals['连续同段长度']=lambda r:min(r['run'],4)
signals['期号mod5']=lambda r:r['p']%5
signals['期号mod7']=lambda r:r['p']%7
signals['期号mod10']=lambda r:r['p']%10
signals['期号mod12']=lambda r:r['p']%12
signals['期号和mod10']=lambda r:sum(int(c) for c in str(r['p']))%10
signals['日mod5']=lambda r:int(r['d'][-2:])%5
signals['日mod10']=lambda r:int(r['d'][-2:])%10
signals['月+日mod5']=lambda r:(int(r['d'][5:7])+int(r['d'][-2:]))%5
signals['星期']=lambda r:__import__('datetime').date(*map(int,r['d'].split('-'))).weekday()
signals['年+期mod10']=lambda r:(int(r['d'][:4])+r['p'])%10

def evaluate(name,fn):
    # 训练段：每信号值 -> 各段计数 -> 找最冷段；验证段：测"实际不落冷段"
    tab=defaultdict(Counter); tab_v=defaultdict(Counter)
    for k in range(30,N):
        v=fn(rows[k])
        (tab if k<cut else tab_v)[v][rows[k]['sg']]+=1
    hit_tot=cold_tot=0; hit_good=0; groups_ok=0
    detail=[]
    for v,cnt in tab.items():
        if sum(cnt.values())<25: continue
        cold=min(range(10),key=lambda s:cnt[s])
        if sum(tab_v[v].values())<10: continue
        tv=tab_v[v]; base=tv.total()
        ok=base-tv[cold]
        detail.append((v,cold,base,ok))
        hit_good+=ok; cold_tot+=base
    base_all=sum(1 for k in range(30,N) if k>=cut and sum(tab[fn(rows[k])].values())>=25 and sum(tab_v[fn(rows[k])].values())>=10)
    if cold_tot<300: return None
    return (name,len(detail),100.0*hit_good/cold_tot,100.0*cold_tot/base_all if base_all else 0)
res=[]
for n,f in signals.items():
    r=evaluate(n,f)
    if r: res.append(r)
print('信号 → 训练定"最冷段"，验证段实测排除准确率（基线90%）')
print('%-18s %3s %8s' % ('信号','格数','排除准确率'))
for n,g,acc,cov in sorted(res,key=lambda x:-x[2]):
    print('%-18s %3d %8.2f%%  (覆盖%.0f%%)'%(n,g,acc,cov))
