import json
from collections import Counter
ao=[x for x in json.load(open('ao_draws.json')) if x['sp']]
N=len(ao)
HD={0:list(range(1,10)),1:list(range(10,20)),2:list(range(20,30)),3:list(range(30,40)),4:list(range(40,50))}
def H(v): return v//10

def stat(seq,label):
    n=len(seq); h=sum(1 for v in seq if v[0]); K=sum(v[1] for v in seq)
    net=h*47-K; cur=0;lng=0;runs=[]
    for v in seq:
        if v[0]:
            if cur: runs.append(cur)
            cur=0
        else: cur+=1; lng=max(lng,cur)
    if cur: runs.append(cur)
    print(f'  {label:34s} {n}期 均码{K/n:5.2f} 命中{100*h/n:5.2f}% 保本{K/n/47*100:5.2f}% 净{net:+6d} 每期{net/n:+.2f} 月{net/n*30:+.0f} 连错{lng} ≥8:{sum(1 for r in runs if r>=8)}')

# walk-forward: 用之前全部数据，按上期头 a 选概率最高的 2 个头
lo,hi=800,2400
seq=[]
for k in range(lo,hi):
    tr=ao[:k]
    M=[[0]*5 for _ in range(5)]
    for i in range(1,len(tr)): M[H(tr[i-1]['sp'])][H(tr[i]['sp'])]+=1
    a=H(tr[k-1]['sp'])
    if sum(M[a])<80:
        best=sorted(range(5), key=lambda b:-(sum(M[x][b] for x in range(5)))/max(1,sum(sum(r) for r in M)))[:2]
    else:
        best=sorted(range(5), key=lambda b:-M[a][b])[:2]
    pool=set(HD[best[0]])|set(HD[best[1]])
    seq.append((ao[k]['sp'] in pool, len(pool), a, tuple(best)))

print('=== walk-forward：按上期头选“最优2个头”，押其全部码（19-20码）===')
stat(seq,'全 1600 期')
stat(seq[:800],'前 800 期')
stat(seq[800:],'后 800 期（样本外）')
print('  选出的头对分布:', dict(Counter(r[3] for r in seq).most_common(8)))
print()
# 逐年
for yy in ('2024','2025','2026'):
    s=[r for r,i in zip(seq,range(lo,hi)) if str(ao[i]['d']).startswith(yy)]
    if s: stat(s, f'  {yy} 年')
print()

# 固定规则（全库最优，含前视，仅参考）
print('=== 固定最优双头（含前视）：上期0→4+3, 1→1+3, 2→0+1, 3→0+4, 4→2+4 ===')
FIX={0:(4,3),1:(1,3),2:(0,1),3:(0,4),4:(2,4)}
s2=[]
for x in ao:
    pass
for k in range(1,N):
    a=H(ao[k-1]['sp']); best=FIX[a]
    pool=set(HD[best[0]])|set(HD[best[1]])
    s2.append((ao[k]['sp'] in pool, len(pool)))
stat(s2,'全库 2462 期（参考）')
# 拆到 800 期后
stat(s2[799:],'第 800 期之后 1663 期')
