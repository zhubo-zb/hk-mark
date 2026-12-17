import json
from collections import Counter
ao=[x for x in json.load(open('ao_draws.json')) if x['sp']]
rec=json.load(open('stat13.json'))['rec']
HD={0:list(range(1,10)),1:list(range(10,20)),2:list(range(20,30)),3:list(range(30,40)),4:list(range(40,50))}
def H(v): return v//10
P19_04=set(HD[0])|set(HD[4])
P19_01=set(HD[0])|set(HD[1])
P29=set(HD[0])|set(HD[2])|set(HD[4])
# 21码：0头全9 + 其余4头各3（均匀铺满5个头）
P21=set(HD[0])|{10,13,16}|{20,23,26}|{30,33,36}|{40,43,46}
# 25码：0头9 + 其余4头各4
P25=set(HD[0])|{10,12,15,18}|{20,23,26,29}|{30,33,36,39}|{40,43,46,49}

def stat(seq,label):
    n=len(seq); h=sum(1 for v in seq if v[0]); K=sum(v[1] for v in seq); net=h*47-K
    cur=0;lng=0;runs=[]
    for v in seq:
        if v[0]:
            if cur: runs.append(cur)
            cur=0
        else: cur+=1; lng=max(lng,cur)
    if cur: runs.append(cur)
    print(f'  {label:24s} {n:4d}期 均码{K/n:5.2f} 命中{100*h/n:5.2f}% 保本{K/n/47*100:5.2f}% 净{net:+6d} 每期{net/n:+.2f} 月{net/n*30:+.0f} 连错{lng:2d} ≥8:{sum(1 for r in runs if r>=8):2d} ≥12:{sum(1 for r in runs if r>=12)}')

def seqof(fn):
    out=[]
    for x in rec:
        k=x['k']; prev=H(ao[k-1]['sp']); pool=fn(prev)
        out.append((ao[k]['sp'] in (pool if pool else set(x['cd'])), len(pool if pool else x['cd'])))
    return out

SCH={
 '19码：0头→0+4, 1头→0+1, 4头→0+4': lambda p: P19_04 if p==0 else (P19_01 if p==1 else (P19_04 if p==4 else None)),
 '21码均匀：三档都用 0头9+其余各3':  lambda p: P21 if p in (0,1,4) else None,
 '25码：三档都用 0头9+其余各4':      lambda p: P25 if p in (0,1,4) else None,
 '29码：4头档→0+2+4, 0头→0+4, 1头→0+1': lambda p: P19_04 if p==0 else (P19_01 if p==1 else (P29 if p==4 else None)),
}
for name,fn in SCH.items():
    print(f'=== {name} ===')
    s=seqof(fn); stat(s,'全1600'); stat(s[:800],'前800'); stat(s[800:],'后800(样本外)')
    for yy in ('2024','2025','2026'):
        stat([v for v,x in zip(s,rec) if str(x['d']).startswith(yy)],'  '+yy)
    print()
print('=== 基线 原13码 ===')
b=[(x['hit'],len(x['cd'])) for x in rec]
stat(b,'全1600'); stat(b[:800],'前800'); stat(b[800:],'后800')
for yy in ('2024','2025','2026'):
    stat([v for v,x in zip(b,rec) if str(x['d']).startswith(yy)],'  '+yy)
