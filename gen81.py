import json
from bisect import bisect_left
from collections import defaultdict,Counter
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
SEG=[(1,5),(6,9),(10,14),(15,19),(20,24),(25,29),(30,34),(35,39),(40,44),(45,49)]
NMS=['01-05','06-09','10-14','15-19','20-24','25-29','30-34','35-39','40-44','45-49']
def si(c):
    for i,(s,e) in enumerate(SEG):
        if s<=c<=e: return i
    return 9
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]
    for j in range(lo,hi):
        r=ao[j]; rows.append(dict(d=r['date'],a=r['sp'],pos=min(j-lo+1,6),hs=h['sp'],sg=si(r['sp']),
            hnums=h['nums'],hn=h['sp']))
N=len(rows);cut=int(N*.6)
SIG={'港头×港尾':lambda r:(r['hs']//10,r['hs']%10),
     '港头×尾×位置':lambda r:(r['hs']//10,r['hs']%10,r['pos']),
     '港头×尾×和尾':lambda r:(r['hs']//10,r['hs']%10,sum(r['hnums'])%10),
     '港特×位置':lambda r:(r['hs'],r['pos']),
     '港尾×位置':lambda r:(r['hs']%10,r['pos']),
     '港和值×位置':lambda r:(sum(r['hnums'])%10,r['pos'])}
for n,f in SIG.items():
    tab=defaultdict(Counter); tv=defaultdict(Counter)
    for k in range(30,N):
        v=f(rows[k]); (tab if k<cut else tv)[v][rows[k]['sg']]+=1
    good=tot=grp=0; multi=0
    for v,c in tab.items():
        if c.total()<25 or tv[v].total()<10: continue
        cold=min(range(10),key=lambda s:c[s])
        good+=tv[v].total()-tv[v][cold]; tot+=tv[v].total(); grp+=1
        if tv[v].total()-tv[v][cold]==tv[v].total(): multi+=1
    print('%-16s 格%3d 覆盖%4d 排除准确率%.2f%%  (全对格%d)'%(n,grp,tot,100.0*good/tot if tot else 0,multi))
# 关键：港头4 时 各段分布（训练 vs 验证）
for g in (4,2,3):
    for phase,name in ((range(30,cut),'训练'),(range(cut,N),'验证')):
        c=Counter(rows[k]['sg'] for k in phase if rows[k]['hs']//10==g)
        tot=sum(c.values())
        parts=' '.join(f'{NMS[s]}:{100.0*c[s]/tot:.1f}%' for s in range(10))
        print(f'港头{g} {name} n={tot}: {parts}')
