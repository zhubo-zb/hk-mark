import json
from collections import Counter
ao=[x for x in json.load(open('ao_draws.json')) if x['sp']]
rec=json.load(open('stat13.json'))['rec']
HD={0:list(range(1,10)),1:list(range(10,20)),2:list(range(20,30)),3:list(range(30,40)),4:list(range(40,50))}
def H(v): return v//10
N=len(ao)

def stat(seq,label,showRuns=False):
    n=len(seq); h=sum(1 for v in seq if v[0]); K=sum(v[1] for v in seq)
    net=h*47-K; cur=0;lng=0;runs=[]
    for v in seq:
        if v[0]:
            if cur: runs.append(cur)
            cur=0
        else: cur+=1; lng=max(lng,cur)
    if cur: runs.append(cur)
    print(f'  {label:38s} {n:4d}期 均码{K/n:5.2f} 命中{100*h/n:5.2f}% 保本{K/n/47*100:5.2f}% 净{net:+6d} 每期{net/n:+.2f} 月{net/n*30:+.0f} 连错{lng} ≥12:{sum(1 for r in runs if r>=12)}')
    return net

print('='*120)
print('【第一层】原 13 码在每种上期头下的“头配比错配”（押的比例 vs 实际开出的比例）')
for p in range(5):
    s=[x for x in rec if H(ao[x['k']-1]['sp'])==p]
    c=Counter(); a=Counter(H(ao[x['k']]['sp']) for x in s)
    for x in s:
        for cc in x['cd']: c[H(cc)]+=1
    n=len(s); tot=13*n
    print(f'  上期{p}头 {n:4d}期:', '  '.join(f'{h}头 押{100*c[h]/tot:5.1f}% 开{100*a[h]/n:5.1f}% (差{100*a[h]/n-100*c[h]/tot:+5.1f})' for h in range(5)))
print()
print('='*120)
print('【第二层】规则 = 0头(9码) + 该上期头下"最热的非0头"全部码，走 walk-forward（每期只用之前数据）')
lo,hi=800,2400
seqs=[[] for _ in range(5)]
for k in range(lo,hi):
    tr=ao[:k]
    M=[[0]*5 for _ in range(5)]
    for i in range(1,len(tr)): M[H(tr[i-1]['sp'])][H(tr[i]['sp'])]+=1
    a=H(tr[k-1]['sp'])
    cand=sorted([b for b in range(1,5)], key=lambda b:-(M[a][b] if sum(M[a])>=60 else -1))[0]
    pool=set(HD[0])|set(HD[cand])
    seqs[a].append((ao[k]['sp'] in pool, len(pool)))
for p in range(5):
    if seqs[p]: stat(seqs[p], f'上期{p}头 → 0头+最热非0头')
allseq=[x for s in seqs for x in s]
stat(allseq,'五档合计（每期都这么打）')
print()
print('【第三层】固定组合：0头 + 该档全库最热的非0头（含前视，看上限）')
FIX={0:4,1:1,2:1,3:4,4:2}
for p in range(5):
    s=[x for x in rec if H(ao[x['k']-1]['sp'])==p]
    pool=set(HD[0])|set(HD[FIX[p]])
    hh=sum(1 for x in s if ao[x['k']]['sp'] in pool)
    net=47*hh-len(pool)*len(s)
    print(f'  上期{p}头 → 0头+{FIX[p]}头({len(pool)}码) {len(s)}期 命中{100*hh/len(s):5.2f}% 保本{len(pool)/47*100:5.2f}% 净{net:+5d} 每期{net/len(s):+.2f}')
    seq=[(ao[x['k']]['sp'] in pool, len(pool)) for x in s]
    if len(seq)>100: stat(seq, f'    (该档连错)')
print()
print('='*120)
print('【第四层】只修最差档：原13码 + 仅“上期4头→0头+4头” vs 只“上期0头→0头+4头” vs 只“上期2头”等，单独看每档替换的增益')
base=[(x['hit'],len(x['cd'])) for x in rec]
stat(base,'基线 原13码')
for p in range(5):
    best=None
    for cand in range(5):
        if cand==p and False: pass
        pool=set(HD[p]) if False else None
    # 试每个 (0头 + X头) 组合只替换这一档
    for cand in range(5):
        if cand==0: continue
        pool=set(HD[0])|set(HD[cand])
        seq=[]
        for x in rec:
            if H(ao[x['k']-1]['sp'])==p: seq.append((ao[x['k']]['sp'] in pool, len(pool)))
            else: seq.append((x['hit'], len(x['cd'])))
        net=sum(1 for v in seq if v[0])*47-sum(v[1] for v in seq)
        cur=0;lng=0
        for v in seq:
            if v[0]: cur=0
            else: cur+=1; lng=max(lng,cur)
        print(f'  只改上期{p}头 → 0头+{cand}头: 净{net:+6d} 每期{net/1600:+.2f} 连错{lng}')
    print()
