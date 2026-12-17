import json
from collections import Counter
ao=[x for x in json.load(open('ao_draws.json')) if x['sp']]
rec=json.load(open('stat13.json'))['rec']
def H(v): return v//10
Z=list(range(1,10))

def pick(x, rule):
    k=x['k']; prev=H(ao[k-1]['sp']); cd=list(x['cd'])
    if prev==4: return Z[:]
    if prev==3 and rule=='B':
        inside=[c for c in cd if c<10]; extra=[c for c in Z if c not in inside]
        zc=(inside+extra)[:9]; pool=[c for c in cd if c not in zc][:4]
        return zc+pool
    return cd

def stat(seq,label):
    n=len(seq); h=sum(1 for v in seq if v[0]); K=sum(v[1] for v in seq)
    net=h*47-K
    cur=0; runs=[]; lng=0
    for v in seq:
        if v[0]:
            if cur: runs.append(cur)
            cur=0
        else:
            cur+=1; lng=max(lng,cur)
    if cur: runs.append(cur)
    print(f'  {label:44s} {n}期 均码{K/n:5.2f} 命中{100*h/n:5.2f}% 净{net:+6d} 每期{net/n:+.2f} 月{net/n*30:+.0f} 连错{lng}')
    if runs:
        print(f'       连错分布: {dict(Counter(runs).most_common(8))}  ≥8:{sum(1 for r in runs if r>=8)}次 ≥12:{sum(1 for r in runs if r>=12)}次')
    return net

for rule,label in (('A','A: 仅上期4头→押01-09(9码)'),('B','B: 上期4头→01-09, 上期3头→0头码拉满9')):
    print(f'=== {label} ===')
    seq=[(ao[x['k']]['sp'] in pick(x,rule), len(pick(x,rule))) for x in rec]
    stat(seq,'全 1600 期')
    # 样本外：前800 / 后800
    stat(seq[:800],'前 800 期（规则来源段）')
    stat(seq[800:],'后 800 期（样本外）')
    # 逐年
    for yy in ('2024','2025','2026'):
        sub=[(ao[x['k']]['sp'] in pick(x,rule), len(pick(x,rule))) for x in rec if str(x['d']).startswith(yy)]
        if sub: stat(sub,f'  {yy} 年')
    print()

print('=== 对照：基线 13 码 ===')
base=[(x['hit'], len(x['cd'])) for x in rec]
stat(base,'全 1600 期')
stat(base[800:],'后 800 期')
print()
print('=== 对照：无条件只押 01-09（9码）===')
z=[(ao[x['k']]['sp'] in Z, 9) for x in rec]
stat(z,'全 1600 期')
print()
print('=== 上期头分布（1600 期）===', dict(Counter(H(ao[x['k']-1]['sp']) for x in rec)))
