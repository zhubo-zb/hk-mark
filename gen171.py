import json
from collections import Counter
ao=[x for x in json.load(open('ao_draws.json')) if x['sp']]
rec=json.load(open('stat13.json'))['rec']
HD={0:list(range(1,10)),1:list(range(10,20)),2:list(range(20,30)),3:list(range(30,40)),4:list(range(40,50))}
def H(v): return v//10
P={p:set(HD[0])|set(HD[x]) for p,x in {0:4,1:1,2:1,3:4,4:4}.items()}

def build(fixmap):
    seq=[]
    for x in rec:
        k=x['k']; prev=H(ao[k-1]['sp']); cd=list(x['cd'])
        pool = P[prev] if prev in fixmap else set(cd)
        seq.append((ao[k]['sp'] in pool, len(pool)))
    return seq
def stat(seq,label):
    n=len(seq); h=sum(1 for v in seq if v[0]); K=sum(v[1] for v in seq)
    net=h*47-K; cur=0;lng=0;runs=[]
    for v in seq:
        if v[0]:
            if cur: runs.append(cur)
            cur=0
        else: cur+=1; lng=max(lng,cur)
    if cur: runs.append(cur)
    print(f'  {label:42s} {n:4d}期 均码{K/n:5.2f} 命中{100*h/n:5.2f}% 净{net:+6d} 每期{net/n:+.2f} 月{net/n*30:+.0f} 连错{lng} ≥8:{sum(1 for r in runs if r>=8):2d} ≥12:{sum(1 for r in runs if r>=12)}')
    return seq

print('基线原13码:'); stat([(x['hit'],len(x['cd'])) for x in rec],'  原13码')
print()
print('=== 逐档叠加修复（每档换成 19 码：01-09 + 选定头全码）===')
print('  规则：上期0头→0+4 | 上期1头→0+1 | 上期2头→0+1 | 上期3头→0+4 | 上期4头→0+4')
combos=[('只改 4头',{4}),('改 4头+1头',{4,1}),('改 4头+1头+0头',{4,1,0}),
        ('改 4头+1头+0头+3头',{4,1,0,3}),('五档全改',{0,1,2,3,4})]
for name,fx in combos:
    s=build(fx)
    stat(s,name)
    stat(s[:800],'   前800')
    stat(s[800:],'   后800(样本外)')
print()
print('=== 逐年（五档全改 vs 只改4头）===')
for fx,name in ({4},"只改4头",{0,1,2,3,4},"五档全改"):
    print(f'  {name}:')
    for yy in ('2024','2025','2026'):
        s=[(ao[x['k']]['sp'] in (P[H(ao[x['k']-1]['sp'])] if H(ao[x['k']-1]['sp']) in fx else set(x['cd'])),
            len(P[H(ao[x['k']-1]['sp'])] if H(ao[x['k']-1]['sp']) in fx else x['cd']))
           for x in rec if str(x['d']).startswith(yy)]
        stat(s,f'    {yy}')
print()
print('基线逐年:')
for yy in ('2024','2025','2026'):
    s=[(x['hit'],len(x['cd'])) for x in rec if str(x['d']).startswith(yy)]
    stat(s,f'    {yy}')
