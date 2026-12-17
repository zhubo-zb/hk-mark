import json, statistics
from collections import Counter, defaultdict
ao=[x for x in json.load(open('ao_draws.json')) if x['sp']]
rec=json.load(open('stat13.json'))['rec']
def H(v): return v//10
Z=list(range(1,10))

def run(rule, name):
    out=[]
    for x in rec:
        k=x['k']; prev=H(ao[k-1]['sp'])
        pool = Z if rule(prev) else x['cd']
        out.append((ao[k]['sp'] in pool, len(pool), prev))
    n=len(out); h=sum(r[0] for r in out); K=sum(r[1] for r in out)
    net=h*47-K
    cur=0;lng=0;sl=[]
    for r in out:
        if r[0]: cur=0
        else: cur+=1; lng=max(lng,cur)
    # 年度
    print(f'{name}')
    print(f'  {n} 期  均码 {K/n:.2f}  命中 {100*h/n:.2f}%  保本 {K/n/47*100:.2f}%  净 {net:+d}  每期 {net/n:+.2f}  月 {net/n*30:+.0f}  最长连错 {lng}')
    return net

print('=== 基线：13 码不救援 ===')
base=[]
for x in rec: base.append((x['hit'], len(x['cd'])))
n=len(base); h=sum(r[0] for r in base); K=sum(r[1] for r in base)
cur=0;lng=0
for r in base:
    if r[0]: cur=0
    else: cur+=1; lng=max(lng,cur)
print(f'  {n} 期  均码 {K/n:.2f}  命中 {100*h/n:.2f}%  净 {h*47-K:+d}  每期 {(h*47-K)/n:+.2f}  最长连错 {lng}')
print()
run(lambda p: p==2, '=== A：上期2头 -> 改押 01-09（9码），其余期 13码 ===')
run(lambda p: p in (2,3), '=== B：上期2或3头 -> 改押 01-09，其余期 13码 ===')
run(lambda p: p==0, '=== C：上期0头 -> 改押 01-09，其余期 13码 ===')
print()
print('=== 上期2头那部分单独看 ===')
sub=[x for x in rec if H(ao[x['k']-1]['sp'])==2]
hh=sum(1 for x in sub if x['hit']); zz=sum(1 for x in sub if ao[x['k']]['sp'] in Z)
print(f'  期数 {len(sub)}  13码命中 {hh} ({100*hh/len(sub):.2f}%)  0头9码命中 {zz} ({100*zz/len(sub):.2f}%)  保本 19.15%  每期 {47*zz/len(sub)-9:+.2f}')
print(f'  13码里含 0头码 平均 {sum(1 for x in sub for c in x["cd"] if c<10)/len(sub):.2f} 个')
