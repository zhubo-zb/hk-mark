import json
from collections import Counter
ao=[x for x in json.load(open('ao_draws.json')) if x['sp']]
rec=json.load(open('stat13.json'))['rec']
def H(v): return v//10
Z=list(range(1,10))

def run(rule, nz, name):
    out=[]
    for x in rec:
        k=x['k']; prev=H(ao[k-1]['sp'])
        cd=list(x['cd'])
        if rule(prev):
            inside=[c for c in cd if c<10]          # 原方案里的 0头码，按原顺序
            outside=[c for c in cd if c>=10]
            extra=[c for c in Z if c not in inside]  # 未入选的 0头码
            take = min(nz, 9)
            zcodes = (inside + extra)[:take]
            keep = len(cd) - len(zcodes)
            # 从原码里补：先保留原 0头，再按原顺序补非0头
            pool = [c for c in cd if c not in zcodes]
            pool = pool[:keep]
            final = zcodes + pool
        else:
            final = cd
        out.append((ao[k]['sp'] in final, len(final)))
    n=len(out); h=sum(r[0] for r in out); K=sum(r[1] for r in out)
    net=h*47-K
    cur=0;lng=0
    for r in out:
        if r[0]: cur=0
        else: cur+=1; lng=max(lng,cur)
    print(f'  {name:46s} {n}期 均码{K/n:5.2f} 命中{100*h/n:5.2f}% 净{net:+6d} 每期{net/n:+.2f} 连错{lng}')
    return net

print('基线 13 码：命中 28.75%  净 +820  每期 +0.51  连错 12')
print()
print('【上期2头时】把 13 码里的 0头码数量从原来的 4.26 个改成 N 个，其余按原序保留：')
for nz in (3,4,5,6,7,8,9):
    run(lambda p: p==2, nz, f'  上期2头 -> 13码中 0头码={nz}')
print()
print('【上期2或3头时】同样调整：')
for nz in (5,6,7,8,9):
    run(lambda p: p in (2,3), nz, f'  上期2/3头 -> 13码中 0头码={nz}')
print()
print('【所有期都调】：')
for nz in (5,6,7,8,9):
    run(lambda p: True, nz, f'  全期 -> 13码中 0头码={nz}')
print()
sub=[x for x in rec if H(ao[x['k']-1]['sp'])==2]
print(f'上期2头 309 期：原13码命中 {sum(1 for x in sub if x["hit"])}/309 = {100*sum(1 for x in sub if x["hit"])/309:.2f}%  净 {47*sum(1 for x in sub if x["hit"])-13*309:+d} 每期 {(47*sum(1 for x in sub if x["hit"])-13*309)/309:+.2f}')
