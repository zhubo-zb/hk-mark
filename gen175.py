import json
from collections import Counter, defaultdict
ao=[x for x in json.load(open('ao_draws.json')) if x['sp']]
rec=json.load(open('stat13.json'))['rec']
HD={0:list(range(1,10)),1:list(range(10,20)),2:list(range(20,30)),3:list(range(30,40)),4:list(range(40,50))}
def H(v): return v//10
SZH={0:9,1:10,2:10,3:10,4:10}
K=13
lo,hi=800,2400

def build(k_drop_worst=True, K=13):
    """walk-forward：算 上期头a -> 本期头h 的概率 p，按 p/size 分配 K 个码，头内取历史最热码"""
    seq=[]
    for k in range(lo,hi):
        tr=ao[:k]
        M=[[0]*5 for _ in range(5)]
        for i in range(1,len(tr)): M[H(tr[i-1]['sp'])][H(tr[i]['sp'])]+=1
        a=H(tr[k-1]['sp'])
        tot=sum(M[a])
        p=[M[a][b]/tot if tot else 0.2 for b in range(5)]
        if k_drop_worst:
            worst=min(range(5), key=lambda b:p[b]); p[worst]=0
        w=[p[b]/SZH[b] if p[b]>0 else 0 for b in range(5)]
        sw=sum(w) or 1
        quota=[w[b]/sw*K for b in range(5)]
        n=[int(q) for q in quota]
        rem=K-sum(n)
        order=sorted(range(5), key=lambda b:-(quota[b]-int(quota[b])))
        for b in order[:rem]: n[b]+=1
        # 头内取该头历史开出次数最多的码
        pool=[]
        for b in range(5):
            if n[b]<=0: continue
            c=Counter(x['sp'] for x in tr if H(x['sp'])==b)
            pool += sorted(HD[b], key=lambda v:(-c[v], v))[:n[b]]
        seq.append((ao[k]['sp'] in set(pool), len(pool)))
    return seq

def stat(seq,label):
    n=len(seq); h=sum(1 for v in seq if v[0]); KK=sum(v[1] for v in seq); net=h*47-KK
    cur=0;lng=0;runs=[]
    for v in seq:
        if v[0]:
            if cur: runs.append(cur)
            cur=0
        else: cur+=1; lng=max(lng,cur)
    if cur: runs.append(cur)
    print(f'  {label:34s} {n:4d}期 均码{KK/n:5.2f} 命中{100*h/n:5.2f}% 净{net:+6d} 每期{net/n:+.2f} 月{net/n*30:+.0f} 连错{lng:2d} ≥8:{sum(1 for r in runs if r>=8):2d} ≥12:{sum(1 for r in runs if r>=12)}')

print('=== 不加码：同样 13 码，按 p/size 重分配（每档踢掉最冷头）===')
s=build(True,13); stat(s,'13码 全档重排')
print('   前800:',end=''); stat(s[:800],'')
print('   后800:',end=''); stat(s[800:],'')
print()
print('=== 不踢冷头版（5个头全参与）===')
s2=build(False,13); stat(s2,'13码 全档重排(含冷头)')
print()

print('=== 基线 原13码（同期）===' )
b=[(x['hit'],len(x['cd'])) for x in rec]
stat(b,'原13码')
print()
print('=== 仅在上期4头那档换成“13码重排”，其余原13码 ===')
seq=[]
for k in range(lo,hi):
    tr=ao[:k]
    M=[[0]*5 for _ in range(5)]
    for i in range(1,len(tr)): M[H(tr[i-1]['sp'])][H(tr[i]['sp'])]+=1
    a=H(tr[k-1]['sp'])
    if a!=4:
        seq.append((ao[k]['sp'] in set(rec[k-lo]['cd']), len(rec[k-lo]['cd']))); continue
    tot=sum(M[a]); p=[M[a][b]/tot for b in range(5)]
    worst=min(range(5), key=lambda b:p[b]); p[worst]=0
    w=[p[b]/SZH[b] if p[b]>0 else 0 for b in range(5)]
    sw=sum(w) or 1; quota=[w[b]/sw*13 for b in range(5)]
    n=[int(q) for q in quota]; rem=13-sum(n)
    for b in sorted(range(5), key=lambda b:-(quota[b]-int(quota[b])))[:rem]: n[b]+=1
    pool=[]
    for b in range(5):
        if n[b]<=0: continue
        c=Counter(x['sp'] for x in tr if H(x['sp'])==b)
        pool += sorted(HD[b], key=lambda v:(-c[v], v))[:n[b]]
    seq.append((ao[k]['sp'] in set(pool), len(pool)))
stat(seq,'只改4头档(13码不变)')
