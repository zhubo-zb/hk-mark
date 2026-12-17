import json
from collections import Counter
ao=[x for x in json.load(open('ao_draws.json')) if x['sp']]
rec=json.load(open('stat13.json'))['rec']
HD={0:list(range(1,10)),1:list(range(10,20)),2:list(range(20,30)),3:list(range(30,40)),4:list(range(40,50))}
def H(v): return v//10
P19=set(HD[0])|set(HD[4]); P29=set(HD[0])|set(HD[2])|set(HD[4])

def stat(seq,label):
    n=len(seq); h=sum(1 for v in seq if v[0]); K=sum(v[1] for v in seq); net=h*47-K
    cur=0;lng=0;runs=[]
    for v in seq:
        if v[0]:
            if cur: runs.append(cur)
            cur=0
        else: cur+=1; lng=max(lng,cur)
    if cur: runs.append(cur)
    print(f'  {label:26s} {n:4d}期 均码{K/n:5.2f} 命中{100*h/n:5.2f}% 净{net:+6d} 每期{net/n:+.2f} 月{net/n*30:+.0f} 连错{lng:2d} ≥8:{sum(1 for r in runs if r>=8):2d} ≥12:{sum(1 for r in runs if r>=12)}')

def rule(p, P):
    if p==0: return P
    if p==1: return P29 if P is P29 else P
    if p==4: return P
    return None
def seqof(P):
    out=[]
    for x in rec:
        k=x['k']; prev=H(ao[k-1]['sp']); pool=rule(prev,P)
        out.append((ao[k]['sp'] in (pool if pool else set(x['cd'])), len(pool if pool else x['cd'])))
    return out

print('=== 三档全改：19 码 vs 29 码，样本外与逐年 ===')
for P,name in ((P19,'19码 0+4头'),(P29,'29码 0+2+4头')):
    print(f' {name}:')
    s=seqof(P); stat(s,'全1600'); stat(s[:800],'前800'); stat(s[800:],'后800(样本外)')
    for yy in ('2024','2025','2026'):
        stat([ (v[0],v[1]) for v,v2 in zip(s,rec) if str(v2['d']).startswith(yy)], '  '+yy)
print()
print('=== “每个头都想有码”的折中版本（只在上期4头那档试）===')
VAR={
 'A 0头9+2头10+4头10 (29)': set(HD[0])|set(HD[2])|set(HD[4]),
 'B 0头9+1/2/3/4各3 (21)': set(HD[0])|{10,13,16}|{20,23,26}|{30,33,36}|{40,43,46},
 'C 0头9+1/2/4头各5 (24)':set(HD[0])|{10,12,14,16,18}|{20,22,24,26,28}|{40,42,44,46,48},
 'D 0头9+全5个头各4 (25)': set(HD[0])|{10,13,16,19}|{20,23,26,29}|{30,33,36,39}|{40,43,46,49},
 'E 五头各6码 (30)':       {2,3,5,7,8,9,10,12,14,16,18,19,20,22,24,26,28,29,30,32,34,36,38,39,40,42,44,46,48,49},
}
for name,pool in VAR.items():
    s=[(ao[x['k']]['sp'] in pool,len(pool)) for x in rec if H(ao[x['k']-1]['sp'])==4]
    hh=sum(1 for v in s if v[0]); net=47*hh-len(pool)*len(s)
    cur=0;lng=0
    for v in s:
        if v[0]: cur=0
        else: cur+=1; lng=max(lng,cur)
    print(f'  {name:26s} 345期 命中{100*hh/345:5.2f}% 保本{len(pool)/47*100:5.2f}% 净{net:+5d} 每期{net/345:+.2f} 该档连错{lng}')
print()
print('=== 覆盖了几个头，对每期净值的边际 ===')
for k,pool in ((2,P19),(3,P29),(4,set(HD[0])|set(HD[1])|set(HD[2])|set(HD[4])),(5,set(range(1,50)))):
    s=[(ao[x['k']]['sp'] in pool,len(pool)) for x in rec if H(ao[x['k']-1]['sp'])==4]
    hh=sum(1 for v in s if v[0]); print(f'  覆盖{k}个头 {len(pool):2d}码: 该档命中{100*hh/345:5.2f}% 保本{len(pool)/47*100:5.2f}% 每期{(47*hh-len(pool)*345)/345:+.2f}')
