import json
from collections import Counter
ao=[x for x in json.load(open('ao_draws.json')) if x['sp']]
rec=json.load(open('stat13.json'))['rec']
KD=list(ao[0].keys()); print('ao 字段:', KD)
HD={0:list(range(1,10)),1:list(range(10,20)),2:list(range(20,30)),3:list(range(30,40)),4:list(range(40,50))}
def H(v): return v//10
P04=set(HD[0])|set(HD[4])

def stat(seq,label):
    n=len(seq); h=sum(1 for v in seq if v[0]); K=sum(v[1] for v in seq)
    net=h*47-K; cur=0;lng=0;runs=[]
    for v in seq:
        if v[0]:
            if cur: runs.append(cur)
            cur=0
        else: cur+=1; lng=max(lng,cur)
    if cur: runs.append(cur)
    print(f'  {label:32s} {n:4d}期 均码{K/n:5.2f} 命中{100*h/n:5.2f}% 保本{K/n/47*100:5.2f}% 净{net:+6d} 每期{net/n:+.2f} 月{net/n*30:+.0f} 连错{lng} ≥8:{sum(1 for r in runs if r>=8)} ≥12:{sum(1 for r in runs if r>=12)}')

seq=[(ao[x['k']]['sp'] in (P04 if H(ao[x['k']-1]['sp'])==4 else set(x['cd'])),
      len(P04 if H(ao[x['k']-1]['sp'])==4 else x['cd'])) for x in rec]
print('=== 规则：上期澳头=4 → 押 01-09 + 40-49（19码）；其余期原 13 码 ===')
stat(seq,'全 1600 期')
stat(seq[:800],'前 800 期')
stat(seq[800:],'后 800 期（样本外）')
for yy in ('2024','2025','2026'):
    s=[(ao[x['k']]['sp'] in (P04 if H(ao[x['k']-1]['sp'])==4 else set(x['cd'])),
       len(P04 if H(ao[x['k']-1]['sp'])==4 else x['cd'])) for x in rec if str(x['d']).startswith(yy)]
    if s: stat(s,f'  {yy} 年')
print()
base=[(x['hit'],len(x['cd'])) for x in rec]
print('基线 13 码对照:')
stat(base,'全 1600 期'); stat(base[800:],'后 800 期')
for yy in ('2024','2025','2026'):
    s=[(x['hit'],len(x['cd'])) for x in rec if str(x['d']).startswith(yy)]
    if s: stat(s,f'  {yy} 年')
print()
print('=== 那 345 期（上期4头）明细：原 13 码 vs 0+4头 ===')
s=[x for x in rec if H(ao[x['k']-1]['sp'])==4]
a1=sum(1 for x in s if x['hit']); a2=sum(1 for x in s if ao[x['k']]['sp'] in P04)
print(f'  原13码 命中{100*a1/len(s):.2f}% 净{47*a1-13*len(s):+d} 每期{(47*a1-13*len(s))/len(s):+.2f}')
print(f'  0+4头 命中{100*a2/len(s):.2f}% 净{47*a2-19*len(s):+d} 每期{(47*a2-19*len(s))/len(s):+.2f}')
print(f'  差: +{(47*a2-19*len(s))-(47*a1-13*len(s))} 注')
